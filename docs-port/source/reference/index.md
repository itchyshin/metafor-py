# Reference

R's own list of the functions: [wviechtb.github.io/metafor](https://wviechtb.github.io/metafor/reference/index.html).

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>.</p>
<div class="note"><p><strong>Start here.</strong> The six names most people need first:</p><ul><li><a href="escalc.html"><code>escalc</code></a>: turn reported numbers into effect sizes and variances.</li><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit the meta-analysis model.</li><li><a href="predict.html"><code>predict</code></a>: estimates and prediction intervals from a fitted model.</li><li><a href="confint.html"><code>confint</code></a>: confidence intervals for tau^2 and the heterogeneity measures.</li><li><a href="forest.html"><code>forest</code></a>: draw a forest plot.</li><li><a href="leave1out.html"><code>leave1out</code></a>: check whether one study drives the result.</li></ul><p class="small">What each status badge means, and the one rule that gives it, is on <a href="../compared-with-r.html">Compared with R</a>.</p></div>
<p>296 exported names of <code>metafor</code> for Python (264 functions, 2 constants, 30 types), grouped in the 12 sections of R <code>metafor</code>'s <code>_pkgdown.yml</code> plus the section <em>Python-side types and helpers</em> (names that have no R counterpart) and a last section, <em>Data types</em> (containers). Each name is listed once, in the section of its main R topic. </p>
<p class="note">Section mapping source: R <code>metafor</code> commit 0031b3ea9d76a38fde69961af957a3fe16f40c1a (directory name of the extracted source archive); DESCRIPTION Version 5.3-4; <code>_pkgdown.yml</code> sha256 <code>5cf9b29dbc13</code>, topics resolved to Rd files through the <code>\alias{}</code> entries of the pinned <code>man/*.Rd</code>. Not independently checked against GitHub (no network use); see the project notes in the repository.</p>
<ul class="toc-list"><li><a href="#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (7)</li>
<li><a href="#model-fitting">Model Fitting</a> (6)</li>
<li><a href="#plots-figures">Plots / Figures</a> (20)</li>
<li><a href="#publication-bias">Publication Bias</a> (7)</li>
<li><a href="#inference-methods">Inference Methods</a> (17)</li>
<li><a href="#model-diagnostics">Model Diagnostics</a> (10)</li>
<li><a href="#print-methods">Print Methods</a> (4)</li>
<li><a href="#extractor-functions">Extractor Functions</a> (9)</li>
<li><a href="#convenience-functions">Convenience Functions</a> (81)</li>
<li><a href="#other-methods">Other Methods</a> (11)</li>
<li><a href="#python-side-types-and-helpers">Python-side types and helpers</a> (94)</li><li><a href="#data-types">Data types</a> (30)</li></ul>
```

## Effect Sizes / Outcome Measures / Data Prep

```{raw} html
<p>Functions to compute various types of effect sizes / outcome measures and for data preparation.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="escalc.html"><code>escalc</code></a></td><td>escalc</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="conv_2x2.html"><code>conv_2x2</code></a></td><td>conv.2x2</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="conv_delta.html"><code>conv_delta</code></a></td><td>conv.delta</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="conv_fivenum.html"><code>conv_fivenum</code></a></td><td>conv.fivenum</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="conv_wald.html"><code>conv_wald</code></a></td><td>conv.wald</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="rcalc.html"><code>rcalc</code></a></td><td>rcalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="vcalc.html"><code>vcalc</code></a></td><td>vcalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
</tbody></table>
```

## Model Fitting

```{raw} html
<p>Main model fitting functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="rma.html"><code>rma</code></a></td><td>rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rma_uni.html"><code>rma_uni</code></a></td><td>rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rma_mh.html"><code>rma_mh</code></a></td><td>rma.mh</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rma_peto.html"><code>rma_peto</code></a></td><td>rma.peto</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rma_mv.html"><code>rma_mv</code></a></td><td>rma.mv</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rma_glmm.html"><code>rma_glmm</code></a></td><td>rma.glmm</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
</tbody></table>
```

## Plots / Figures

```{raw} html
<p>Functions for creating various types of plots and figures.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="forest.html"><code>forest</code></a></td><td>forest, forest.cumul.rma, forest.default, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="funnel.html"><code>funnel</code></a></td><td>funnel, funnel.default, funnel.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="radial.html"><code>radial</code></a></td><td>radial, radial.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="labbe.html"><code>labbe</code></a></td><td>labbe, labbe.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="baujat.html"><code>baujat</code></a></td><td>baujat, baujat.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="llplot.html"><code>llplot</code></a></td><td>llplot</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="qqnorm.html"><code>qqnorm</code></a></td><td>qqnorm.rma.glmm, qqnorm.rma.mh, qqnorm.rma.mv, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="regplot.html"><code>regplot</code></a></td><td>regplot, regplot.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="addpoly.html"><code>addpoly</code></a></td><td>addpoly, addpoly.default, addpoly.predict.rma, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="gosh.html"><code>gosh</code></a></td><td>gosh, gosh.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot_gosh.html"><code>plot_gosh</code></a></td><td>plot.gosh.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot_rma.html"><code>plot_rma</code></a></td><td>plot.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot_infl.html"><code>plot_infl</code></a></td><td>plot.infl.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot_cumul.html"><code>plot_cumul</code></a></td><td>plot.cumul.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot_profile.html"><code>plot_profile</code></a></td><td>plot.profile.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="profile.html"><code>profile</code></a></td><td>profile.rma.uni, profile.rma.mv</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="profile_rma_ls.html"><code>profile_rma_ls</code></a></td><td>profile.rma.ls</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="profile_selmodel.html"><code>profile_selmodel</code></a></td><td>profile.rma.uni.selmodel</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="plot.html"><code>plot</code></a></td><td>plot.cumul.rma, plot.gosh.rma, plot.infl.rma.uni, ...</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="points.html"><code>points</code></a></td><td>points.regplot</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Publication Bias

```{raw} html
<p>Functions for detecting, assessing the impact of, and correcting for publication bias (funnel plot asymmetry / small-study effects).</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="selmodel.html"><code>selmodel</code></a></td><td>selmodel, selmodel.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="trimfill.html"><code>trimfill</code></a></td><td>trimfill, trimfill.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="regtest.html"><code>regtest</code></a></td><td>regtest</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="ranktest.html"><code>ranktest</code></a></td><td>ranktest</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="fsn.html"><code>fsn</code></a></td><td>fsn</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="tes.html"><code>tes</code></a></td><td>tes</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="hc.html"><code>hc</code></a></td><td>hc, hc.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
</tbody></table>
```

## Inference Methods

```{raw} html
<p>Functions for drawing inferences based on meta-analytic models and for assessing the model fit.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="anova.html"><code>anova</code></a></td><td>anova.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="blup.html"><code>blup</code></a></td><td>blup, blup.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="confint.html"><code>confint</code></a></td><td>confint.matreg, confint.rma.glmm, confint.rma.ls, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="fitstats.html"><code>fitstats</code></a></td><td>fitstats, fitstats.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="predict.html"><code>predict</code></a></td><td>predict.matreg, predict.rma, predict.rma.ls</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="ranef.html"><code>ranef</code></a></td><td>ranef, ranef.rma.mv, ranef.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="robust.html"><code>robust</code></a></td><td>robust, robust.rma.mv, robust.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="permutest.html"><code>permutest</code></a></td><td>permutest, permutest.rma.ls, permutest.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="df_residual.html"><code>df_residual</code></a></td><td>df.residual.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="nobs.html"><code>nobs</code></a></td><td>nobs.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="fitted.html"><code>fitted</code></a></td><td>fitted.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="deviance.html"><code>deviance</code></a></td><td>deviance.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="cumul.html"><code>cumul</code></a></td><td>cumul, cumul.rma.mh, cumul.rma.peto, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="hettest.html"><code>hettest</code></a></td><td>hettest</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="permutest_ls.html"><code>permutest_ls</code></a></td><td>permutest.rma.ls</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="update.html"><code>update</code></a></td><td>update.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="simulate.html"><code>simulate</code></a></td><td>simulate.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Model Diagnostics

```{raw} html
<p>Functions for identifying outliers / influential studies, sensitivity analyses, and checking for multicollinearity.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="cooks_distance.html"><code>cooks_distance</code></a></td><td>cooks.distance.rma.mv, cooks.distance.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="hatvalues.html"><code>hatvalues</code></a></td><td>hatvalues.rma.mv, hatvalues.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="influence.html"><code>influence</code></a></td><td>influence.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="leave1out.html"><code>leave1out</code></a></td><td>leave1out, leave1out.rma.mh, leave1out.rma.peto, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rstandard.html"><code>rstandard</code></a></td><td>rstandard.rma.mh, rstandard.rma.mv, rstandard.rma.peto, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="rstudent.html"><code>rstudent</code></a></td><td>rstudent.rma.mh, rstudent.rma.mv, rstudent.rma.peto, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="weights.html"><code>weights</code></a></td><td>weights.rma.glmm, weights.rma.mh, weights.rma.mv, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="residuals.html"><code>residuals</code></a></td><td>residuals.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="dfbetas.html"><code>dfbetas</code></a></td><td>dfbetas.rma.mv, dfbetas.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="vif.html"><code>vif</code></a></td><td>vif, vif.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
</tbody></table>
```

## Print Methods

```{raw} html
<p>Print methods.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="summary_escalc.html"><code>summary_escalc</code></a></td><td>summary.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="print_escalc.html"><code>print_escalc</code></a></td><td>print.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="format_escalc.html"><code>format_escalc</code></a></td><td>format.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="summary.html"><code>summary</code></a></td><td>summary.escalc, summary.matreg, summary.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Extractor Functions

```{raw} html
<p>Functions to extract various elements from model objects.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="vcov.html"><code>vcov</code></a></td><td>vcov.deltamethod, vcov.matreg, vcov.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="coef.html"><code>coef</code></a></td><td>coef.deltamethod, coef.matreg, coef.permutest.rma.uni, ...</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="logLik.html"><code>logLik</code></a></td><td>logLik.matreg, logLik.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="AIC.html"><code>AIC</code></a></td><td>AIC.matreg, AIC.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="BIC.html"><code>BIC</code></a></td><td>BIC.matreg, BIC.rma</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="model_matrix.html"><code>model_matrix</code></a></td><td>model.matrix.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="se.html"><code>se</code></a></td><td>se, se.default, se.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="sigma.html"><code>sigma</code></a></td><td>sigma.matreg</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="formula.html"><code>formula</code></a></td><td>formula.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Convenience Functions

```{raw} html
<p>Miscellaneous convenience functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr class="group-row"><td colspan="3"><a href="topics/transf.html"><code>transf_*</code>: 58 transformation functions</a>, documented together with a short page for each. <details class="rd-shared"><summary>List all of them</summary><table class="ref"><tbody><tr><td><a href="transf_abt.html"><code>transf_abt</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ahw.html"><code>transf_ahw</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_arcsin.html"><code>transf_arcsin</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_clestod.html"><code>transf_clestod</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtobesd.html"><code>transf_dtobesd</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtocles.html"><code>transf_dtocles</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtocles_int.html"><code>transf_dtocles_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtocliffd.html"><code>transf_dtocliffd</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtolnor_logis.html"><code>transf_dtolnor_logis</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtolnor_norm.html"><code>transf_dtolnor_norm</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtomd.html"><code>transf_dtomd</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtoovl.html"><code>transf_dtoovl</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtorbis.html"><code>transf_dtorbis</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtorpb.html"><code>transf_dtorpb</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtou1.html"><code>transf_dtou1</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtou2.html"><code>transf_dtou2</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_dtou3.html"><code>transf_dtou3</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_exp_int.html"><code>transf_exp_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_exp_mode.html"><code>transf_exp_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iabt.html"><code>transf_iabt</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iabt_int.html"><code>transf_iabt_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iabt_mode.html"><code>transf_iabt_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iahw.html"><code>transf_iahw</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iahw_int.html"><code>transf_iahw_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iahw_mode.html"><code>transf_iahw_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iarcsin.html"><code>transf_iarcsin</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iarcsin_int.html"><code>transf_iarcsin_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iarcsin_mode.html"><code>transf_iarcsin_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iirft.html"><code>transf_iirft</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ilogit.html"><code>transf_ilogit</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ilogit_int.html"><code>transf_ilogit_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ilogit_mode.html"><code>transf_ilogit_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ipft.html"><code>transf_ipft</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ipft_hm.html"><code>transf_ipft_hm</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iprobit.html"><code>transf_iprobit</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iprobit_int.html"><code>transf_iprobit_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_iprobit_mode.html"><code>transf_iprobit_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_irft.html"><code>transf_irft</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_isqrt.html"><code>transf_isqrt</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortod_logis.html"><code>transf_lnortod_logis</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortod_norm.html"><code>transf_lnortod_norm</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortord.html"><code>transf_lnortord</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortorr.html"><code>transf_lnortorr</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortortet_digby.html"><code>transf_lnortortet_digby</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_lnortortet_pearson.html"><code>transf_lnortortet_pearson</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_logit.html"><code>transf_logit</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_pft.html"><code>transf_pft</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_probit.html"><code>transf_probit</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_r2toz.html"><code>transf_r2toz</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_rpbtod.html"><code>transf_rpbtod</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_rpbtorbis.html"><code>transf_rpbtorbis</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_rtod.html"><code>transf_rtod</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_rtorpb.html"><code>transf_rtorpb</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_rtoz.html"><code>transf_rtoz</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ztor.html"><code>transf_ztor</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ztor2.html"><code>transf_ztor2</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ztor_int.html"><code>transf_ztor_int</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr><tr><td><a href="transf_ztor_mode.html"><code>transf_ztor_mode</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td></tr></tbody></table></details></td></tr>
<tr><td><a href="aggregate_escalc.html"><code>aggregate_escalc</code></a></td><td>aggregate.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="fmtp.html"><code>fmtp</code></a></td><td>fmtp</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="fmtp2.html"><code>fmtp2</code></a></td><td>fmtp2</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="fmtt.html"><code>fmtt</code></a></td><td>fmtt</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="fmtx.html"><code>fmtx</code></a></td><td>fmtx</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="replmiss.html"><code>replmiss</code></a></td><td>replmiss</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="dfround.html"><code>dfround</code></a></td><td>dfround</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="to_long.html"><code>to_long</code></a></td><td>to.long</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="to_table.html"><code>to_table</code></a></td><td>to.table</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="to_wide.html"><code>to_wide</code></a></td><td>to.wide</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="blsplit.html"><code>blsplit</code></a></td><td>blsplit</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="bldiag.html"><code>bldiag</code></a></td><td>bldiag</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="matreg.html"><code>matreg</code></a></td><td>matreg</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="getmfopt.html"><code>getmfopt</code></a></td><td>getmfopt</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="setmfopt.html"><code>setmfopt</code></a></td><td>setmfopt</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="emmprep.html"><code>emmprep</code></a></td><td>emmprep</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="reporter.html"><code>reporter</code></a></td><td>reporter, reporter.rma.uni</td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td></tr>
<tr><td><a href="contrmat.html"><code>contrmat</code></a></td><td>contrmat</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="pairmat.html"><code>pairmat</code></a></td><td>pairmat</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="vec2mat.html"><code>vec2mat</code></a></td><td>vec2mat</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="cmicalc.html"><code>cmicalc</code></a></td><td>cmicalc</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="deltamethod.html"><code>deltamethod</code></a></td><td>deltamethod</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="aggregate.html"><code>aggregate</code></a></td><td>aggregate.escalc</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Other Methods

```{raw} html
<p>Other method functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="getitem_escalc.html"><code>getitem_escalc</code></a></td><td>[.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a></td><td>$&lt;-.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="cbind_escalc.html"><code>cbind_escalc</code></a></td><td>cbind.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="rbind_escalc.html"><code>rbind_escalc</code></a></td><td>rbind.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="head_escalc.html"><code>head_escalc</code></a></td><td>head.escalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
<tr><td><a href="as_data_frame.html"><code>as_data_frame</code></a></td><td>as.data.frame.anova.rma, as.data.frame.confint.rma, as.data.frame.list.anova.rma, ...</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_matrix.html"><code>as_matrix</code></a></td><td>as.matrix.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="head.html"><code>head</code></a></td><td>head.list.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="tail.html"><code>tail</code></a></td><td>tail.list.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="cbind.html"><code>cbind</code></a></td><td>cbind.escalc</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="rbind.html"><code>rbind</code></a></td><td>rbind.escalc</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Python-side types and helpers

```{raw} html
<p>Exported names with no R function of the same name: result containers, array and frame helpers, constants and build helpers of <code>metafor</code> for Python.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="NA.html"><code>NA</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="IMPLEMENTED.html"><code>IMPLEMENTED</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="new_escalc.html"><code>new_escalc</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="default_digits.html"><code>default_digits</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="copy_escalc.html"><code>copy_escalc</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="escalc_info.html"><code>escalc_info</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="register_escalc_methods.html"><code>register_escalc_methods</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="unregister_escalc_methods.html"><code>unregister_escalc_methods</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="get_digits.html"><code>get_digits</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="space_on.html"><code>space_on</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="reporter_rmd.html"><code>reporter_rmd</code></a></td><td>reporter.rma.uni</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="load_metadat.html"><code>load_metadat</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="list_metadat.html"><code>list_metadat</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="load_dataset.html"><code>load_dataset</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="list_datasets.html"><code>list_datasets</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="dataset_info.html"><code>dataset_info</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="vcv_phylo.html"><code>vcv_phylo</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="coef_deltamethod.html"><code>coef_deltamethod</code></a></td><td>coef.deltamethod</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="vcov_deltamethod.html"><code>vcov_deltamethod</code></a></td><td>vcov.deltamethod</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="render_deltamethod.html"><code>render_deltamethod</code></a></td><td>print.deltamethod</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="print_deltamethod.html"><code>print_deltamethod</code></a></td><td>print.deltamethod</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="se_default.html"><code>se_default</code></a></td><td>se.default</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="se_rma.html"><code>se_rma</code></a></td><td>se.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="formula_rma.html"><code>formula_rma</code></a></td><td>formula.rma</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="model_matrix_rma.html"><code>model_matrix_rma</code></a></td><td>model.matrix.rma</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="update_rma.html"><code>update_rma</code></a></td><td>update.rma</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="simulate_rma.html"><code>simulate_rma</code></a></td><td>simulate.rma</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="update_formula.html"><code>update_formula</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="deparse_formula.html"><code>deparse_formula</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="fit_call.html"><code>fit_call</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="rnorm.html"><code>rnorm</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="subset_list_rma.html"><code>subset_list_rma</code></a></td><td>[.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="set_list_rma.html"><code>set_list_rma</code></a></td><td>$&lt;-.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="head_list_rma.html"><code>head_list_rma</code></a></td><td>head.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="tail_list_rma.html"><code>tail_list_rma</code></a></td><td>tail.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_list_rma.html"><code>as_data_frame_list_rma</code></a></td><td>as.data.frame.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_matrix_list_rma.html"><code>as_matrix_list_rma</code></a></td><td>as.matrix.list.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_vcovmat.html"><code>as_vcovmat</code></a></td><td>vcov.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="vcov_mat.html"><code>vcov_mat</code></a></td><td>vcov.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="subset_vcovmat.html"><code>subset_vcovmat</code></a></td><td>[.vcovmat</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="format_vcovmat.html"><code>format_vcovmat</code></a></td><td>print.vcovmat</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_anova.html"><code>as_data_frame_anova</code></a></td><td>as.data.frame.anova.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_list_anova.html"><code>as_data_frame_list_anova</code></a></td><td>as.data.frame.list.anova.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="format_list_anova.html"><code>format_list_anova</code></a></td><td>print.list.anova.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="print_list_anova.html"><code>print_list_anova</code></a></td><td>print.list.anova.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_confint.html"><code>as_data_frame_confint</code></a></td><td>as.data.frame.confint.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_list_confint.html"><code>as_data_frame_list_confint</code></a></td><td>as.data.frame.list.confint.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="as_data_frame_vif.html"><code>as_data_frame_vif</code></a></td><td>as.data.frame.vif.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="summary_matreg.html"><code>summary_matreg</code></a></td><td>summary.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="format_matreg.html"><code>format_matreg</code></a></td><td>print.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="format_summary_matreg.html"><code>format_summary_matreg</code></a></td><td>print.summary.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="print_matreg.html"><code>print_matreg</code></a></td><td>print.matreg, print.summary.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="confint_matreg.html"><code>confint_matreg</code></a></td><td>confint.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="format_confint_matreg.html"><code>format_confint_matreg</code></a></td><td>print.confint.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="print_confint_matreg.html"><code>print_confint_matreg</code></a></td><td>print.confint.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="predict_matreg.html"><code>predict_matreg</code></a></td><td>predict.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="format_predict_matreg.html"><code>format_predict_matreg</code></a></td><td>predict.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="print_predict_matreg.html"><code>print_predict_matreg</code></a></td><td>predict.matreg</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="render_rma_mv.html"><code>render_rma_mv</code></a></td><td>print.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 84 of 85)">Checked against R (translation test, 84 of 85)</span></td></tr>
<tr><td><a href="render_summary_rma_mv.html"><code>render_summary_rma_mv</code></a></td><td>print.summary.rma</td><td><span class="badge tr" title="Checked against R (translation test, 84 of 85)">Checked against R (translation test, 84 of 85)</span></td></tr>
<tr><td><a href="abbreviate.html"><code>abbreviate</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 84 of 85)">Checked against R (translation test, 84 of 85)</span></td></tr>
<tr><td><a href="confint_rma_mv.html"><code>confint_rma_mv</code></a></td><td>confint.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 2 of 2)">Checked against R (translation test, 2 of 2)</span></td></tr>
<tr><td><a href="ranef_mv.html"><code>ranef_mv</code></a></td><td>ranef.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="weights_mv.html"><code>weights_mv</code></a></td><td>weights.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="residuals_mv.html"><code>residuals_mv</code></a></td><td>residuals.rma</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="anova_mv.html"><code>anova_mv</code></a></td><td>anova.rma</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="cooks_distance_mv.html"><code>cooks_distance_mv</code></a></td><td>cooks.distance.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="dfbetas_mv.html"><code>dfbetas_mv</code></a></td><td>dfbetas.rma.mv</td><td><span class="badge tr" title="Checked against R (translation test, 5 of 5)">Checked against R (translation test, 5 of 5)</span></td></tr>
<tr><td><a href="render_fsn.html"><code>render_fsn</code></a></td><td>print.fsn</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_regtest.html"><code>render_regtest</code></a></td><td>print.regtest</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_ranktest.html"><code>render_ranktest</code></a></td><td>print.ranktest</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_tes.html"><code>render_tes</code></a></td><td>print.tes</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_hc.html"><code>render_hc</code></a></td><td>print.hc.rma.uni</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_hettest.html"><code>render_hettest</code></a></td><td>print.hettest</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_vif.html"><code>render_vif</code></a></td><td>print.vif.rma</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_infl.html"><code>render_infl</code></a></td><td>print.infl.rma.uni</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_bias_result.html"><code>render_bias_result</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 60 of 61)">Checked against R (translation test, 60 of 61)</span></td></tr>
<tr><td><a href="render_permutest.html"><code>render_permutest</code></a></td><td>print.permutest.rma.uni</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="render_gosh.html"><code>render_gosh</code></a></td><td>print.gosh.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="render_profile.html"><code>render_profile</code></a></td><td>print.profile.rma</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="render_selmodel.html"><code>render_selmodel</code></a></td><td>print.rma.uni</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="format_real.html"><code>format_real</code></a></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 1 of 1)">Checked against R (translation test, 1 of 1)</span></td></tr>
<tr><td><a href="confint_selmodel.html"><code>confint_selmodel</code></a></td><td>confint.rma.uni.selmodel</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="plot_selmodel.html"><code>plot_selmodel</code></a></td><td>plot.rma.uni.selmodel</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="plot_permutest.html"><code>plot_permutest</code></a></td><td>plot.permutest.rma.uni</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="plot_vif.html"><code>plot_vif</code></a></td><td>plot.vif.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="points_regplot.html"><code>points_regplot</code></a></td><td>points.regplot</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="plot_rma_mv.html"><code>plot_rma_mv</code></a></td><td>plot.rma.mv</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="plot_rma_glmm.html"><code>plot_rma_glmm</code></a></td><td>plot.rma.glmm</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="qqnorm_rma_mv.html"><code>qqnorm_rma_mv</code></a></td><td>qqnorm.rma.mv</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="qqnorm_rma_glmm.html"><code>qqnorm_rma_glmm</code></a></td><td>qqnorm.rma.glmm</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="get_na_action.html"><code>get_na_action</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="set_na_action.html"><code>set_na_action</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="model_matrix_rhs.html"><code>model_matrix_rhs</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Data types

```{raw} html
<p>These are the containers that functions above take or return (for example the table that <code>escalc</code> returns, or a fitted model). You rarely create them by hand; each page says what the type holds.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="Escalc-class.html"><code>Escalc</code></a> <span class="tag">type</span></td><td>class escalc</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="AttrArray.html"><code>AttrArray</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="NamedVector.html"><code>NamedVector</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RDataFrame.html"><code>RDataFrame</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RStrVec.html"><code>RStrVec</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RFactor.html"><code>RFactor</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RMatrix.html"><code>RMatrix</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RFrame.html"><code>RFrame</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="Factor.html"><code>Factor</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RArray.html"><code>RArray</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RSparse.html"><code>RSparse</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RList.html"><code>RList</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaLs.html"><code>RmaLs</code></a> <span class="tag">type</span></td><td>class rma.ls</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaUni.html"><code>RmaUni</code></a> <span class="tag">type</span></td><td>class rma.uni</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaMv.html"><code>RmaMv</code></a> <span class="tag">type</span></td><td>class rma.mv</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaGlmm.html"><code>RmaGlmm</code></a> <span class="tag">type</span></td><td>class rma.glmm</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="ListRma.html"><code>ListRma</code></a> <span class="tag">type</span></td><td>class list.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="NamedVec.html"><code>NamedVec</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaMh.html"><code>RmaMh</code></a> <span class="tag">type</span></td><td>class rma.mh</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaPeto.html"><code>RmaPeto</code></a> <span class="tag">type</span></td><td>class rma.peto</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="Matreg-class.html"><code>Matreg</code></a> <span class="tag">type</span></td><td>class matreg</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="EmmGrid.html"><code>EmmGrid</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="MetaforWarning.html"><code>MetaforWarning</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="DeltaMethod-class.html"><code>DeltaMethod</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="RmaCall.html"><code>RmaCall</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 94 of 94)">Checked against R (translation test, 94 of 94)</span></td></tr>
<tr><td><a href="SummaryMatreg.html"><code>SummaryMatreg</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="ConfintMatreg.html"><code>ConfintMatreg</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="PredictMatreg.html"><code>PredictMatreg</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 27 of 27)">Checked against R (translation test, 27 of 27)</span></td></tr>
<tr><td><a href="ConfintMvError.html"><code>ConfintMvError</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge tr" title="Checked against R (translation test, 2 of 2)">Checked against R (translation test, 2 of 2)</span></td></tr>
<tr><td><a href="SelmodelCIError.html"><code>SelmodelCIError</code></a> <span class="tag">type</span></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## R help topics

```{raw} html
<p>Every help page of R <code>metafor</code> 5.3-4, translated for Python, in R's section order (Description, Usage, Arguments, Details, Value, Note, Author, References, See Also, Examples). 114 help pages; each function page above shows the page that documents it. 243 exported functions have a help page; 21 Python-only helpers and the 30 types have none.</p>
<table class="ref"><thead><tr><th>Help page</th><th>Title</th><th>Python functions</th></tr></thead><tbody>
<tr><td><a href="topics/addpoly.html"><code>addpoly</code></a></td><td>Add Polygons to Forest Plots</td><td><a href="addpoly.html"><code>addpoly</code></a></td></tr>
<tr><td><a href="topics/addpoly.default.html"><code>addpoly.default</code></a></td><td>Add Polygons to Forest Plots (Default Method)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/addpoly.predict.rma.html"><code>addpoly.predict.rma</code></a></td><td>Add Polygons to Forest Plots (Method for &#x27;predict.rma&#x27; Objects)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/addpoly.rma.html"><code>addpoly.rma</code></a></td><td>Add Polygons to Forest Plots (Method for &#x27;rma&#x27; Objects)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/aggregate.escalc.html"><code>aggregate.escalc</code></a></td><td>Aggregate Multiple Estimates Within Studies</td><td><a href="aggregate_escalc.html"><code>aggregate_escalc</code></a>, <a href="aggregate.html"><code>aggregate</code></a></td></tr>
<tr><td><a href="topics/anova.rma.html"><code>anova.rma</code></a></td><td>Likelihood Ratio and Wald-Type Tests for &#x27;rma&#x27; Objects</td><td><a href="anova.html"><code>anova</code></a>, <a href="anova_mv.html"><code>anova_mv</code></a></td></tr>
<tr><td><a href="topics/baujat.html"><code>baujat</code></a></td><td>Baujat Plots for Fitted Models</td><td><a href="baujat.html"><code>baujat</code></a></td></tr>
<tr><td><a href="topics/bldiag.html"><code>bldiag</code></a></td><td>Construct Block Diagonal Matrix</td><td><a href="bldiag.html"><code>bldiag</code></a></td></tr>
<tr><td><a href="topics/blsplit.html"><code>blsplit</code></a></td><td>Split Block Diagonal Matrix</td><td><a href="blsplit.html"><code>blsplit</code></a></td></tr>
<tr><td><a href="topics/blup.html"><code>blup</code></a></td><td>Best Linear Unbiased Predictions for RmaUni Objects</td><td><a href="blup.html"><code>blup</code></a></td></tr>
<tr><td><a href="topics/cmicalc.html"><code>cmicalc</code></a></td><td>Calculate the Bias Correction Factor for SMDs and Related Measures</td><td><a href="cmicalc.html"><code>cmicalc</code></a></td></tr>
<tr><td><a href="topics/coef.permutest.rma.uni.html"><code>coef.permutest.rma.uni</code></a></td><td>Extract the Model Coefficient Table from &#x27;permutest.rma.uni&#x27; Objects</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/coef.rma.html"><code>coef.rma</code></a></td><td>Extract the Model Coefficients and Coefficient Table from &#x27;rma&#x27; and &#x27;summary.rma&#x27; Objects</td><td><a href="coef.html"><code>coef</code></a></td></tr>
<tr><td><a href="topics/confint.rma.html"><code>confint.rma</code></a></td><td>Confidence Intervals for &#x27;rma&#x27; Objects</td><td><a href="confint.html"><code>confint</code></a>, <a href="confint_rma_mv.html"><code>confint_rma_mv</code></a>, <a href="confint_selmodel.html"><code>confint_selmodel</code></a></td></tr>
<tr><td><a href="topics/contrmat.html"><code>contrmat</code></a></td><td>Construct Contrast Matrix for Two-Group Comparisons</td><td><a href="contrmat.html"><code>contrmat</code></a></td></tr>
<tr><td><a href="topics/conv.2x2.html"><code>conv.2x2</code></a></td><td>Reconstruct Cell Frequencies of 2×2 Tables</td><td><a href="conv_2x2.html"><code>conv_2x2</code></a></td></tr>
<tr><td><a href="topics/conv.delta.html"><code>conv.delta</code></a></td><td>Transform Estimates and their Sampling Variances using the Delta Method</td><td><a href="conv_delta.html"><code>conv_delta</code></a></td></tr>
<tr><td><a href="topics/conv.fivenum.html"><code>conv.fivenum</code></a></td><td>Estimate Means and Standard Deviations from Five-Number Summary Values</td><td><a href="conv_fivenum.html"><code>conv_fivenum</code></a></td></tr>
<tr><td><a href="topics/conv.wald.html"><code>conv.wald</code></a></td><td>Convert Wald-Type Confidence Intervals and Tests to Sampling Variances</td><td><a href="conv_wald.html"><code>conv_wald</code></a></td></tr>
<tr><td><a href="topics/cumul.html"><code>cumul</code></a></td><td>Cumulative Meta-Analysis for &#x27;rma&#x27; Objects</td><td><a href="cumul.html"><code>cumul</code></a></td></tr>
<tr><td><a href="topics/deltamethod.html"><code>deltamethod</code></a></td><td>Apply the (Multivariate) Delta Method</td><td><a href="deltamethod.html"><code>deltamethod</code></a></td></tr>
<tr><td><a href="topics/dfround.html"><code>dfround</code></a></td><td>Round Variables in a Data Frame</td><td><a href="dfround.html"><code>dfround</code></a></td></tr>
<tr><td><a href="topics/emmprep.html"><code>emmprep</code></a></td><td>Create a Reference Grid for the &#x27;emmeans&#x27; Function</td><td><a href="emmprep.html"><code>emmprep</code></a></td></tr>
<tr><td><a href="topics/escalc.html"><code>escalc</code></a></td><td>Calculate Effect Sizes and Outcome Measures</td><td><a href="escalc.html"><code>escalc</code></a></td></tr>
<tr><td><a href="topics/fitstats.html"><code>fitstats</code></a></td><td>Fit Statistics and Information Criteria for &#x27;rma&#x27; Objects</td><td><a href="fitstats.html"><code>fitstats</code></a>, <a href="df_residual.html"><code>df_residual</code></a>, <a href="nobs.html"><code>nobs</code></a>, <a href="logLik.html"><code>logLik</code></a>, <a href="deviance.html"><code>deviance</code></a>, <a href="AIC.html"><code>AIC</code></a>, <a href="BIC.html"><code>BIC</code></a></td></tr>
<tr><td><a href="topics/fitted.rma.html"><code>fitted.rma</code></a></td><td>Fitted Values for &#x27;rma&#x27; Objects</td><td><a href="fitted.html"><code>fitted</code></a></td></tr>
<tr><td><a href="topics/forest.html"><code>forest</code></a></td><td>Forest Plots</td><td><a href="forest.html"><code>forest</code></a></td></tr>
<tr><td><a href="topics/forest.cumul.rma.html"><code>forest.cumul.rma</code></a></td><td>Forest Plots (Method for &#x27;cumul.rma&#x27; Objects)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/forest.default.html"><code>forest.default</code></a></td><td>Forest Plots (Default Method)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/forest.rma.html"><code>forest.rma</code></a></td><td>Forest Plots (Method for &#x27;rma&#x27; Objects)</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/formatters.html"><code>formatters</code></a></td><td>Formatter Functions</td><td><a href="fmtp.html"><code>fmtp</code></a>, <a href="fmtp2.html"><code>fmtp2</code></a>, <a href="fmtt.html"><code>fmtt</code></a>, <a href="fmtx.html"><code>fmtx</code></a></td></tr>
<tr><td><a href="topics/formula.rma.html"><code>formula.rma</code></a></td><td>Extract the Model Formula from &#x27;rma&#x27; Objects</td><td><a href="formula_rma.html"><code>formula_rma</code></a>, <a href="formula.html"><code>formula</code></a></td></tr>
<tr><td><a href="topics/fsn.html"><code>fsn</code></a></td><td>Fail-Safe N Analysis (File Drawer Analysis)</td><td><a href="fsn.html"><code>fsn</code></a></td></tr>
<tr><td><a href="topics/funnel.html"><code>funnel</code></a></td><td>Funnel Plots</td><td><a href="funnel.html"><code>funnel</code></a></td></tr>
<tr><td><a href="topics/gosh.html"><code>gosh</code></a></td><td>GOSH Plots for &#x27;rma&#x27; Objects</td><td><a href="gosh.html"><code>gosh</code></a></td></tr>
<tr><td><a href="topics/hc.html"><code>hc</code></a></td><td>Meta-Analysis based on the Method by Henmi and Copas (2010)</td><td><a href="hc.html"><code>hc</code></a></td></tr>
<tr><td><a href="topics/hettest.html"><code>hettest</code></a></td><td>Test for Heteroscedastic Heterogeneity</td><td><a href="hettest.html"><code>hettest</code></a>, <a href="render_hettest.html"><code>render_hettest</code></a></td></tr>
<tr><td><a href="topics/influence.rma.mv.html"><code>influence.rma.mv</code></a></td><td>Model Diagnostics for &#x27;rma.mv&#x27; Objects</td><td><a href="cooks_distance_mv.html"><code>cooks_distance_mv</code></a>, <a href="dfbetas_mv.html"><code>dfbetas_mv</code></a></td></tr>
<tr><td><a href="topics/influence.rma.uni.html"><code>influence.rma.uni</code></a></td><td>Model Diagnostics for &#x27;rma.uni&#x27; Objects</td><td><a href="cooks_distance.html"><code>cooks_distance</code></a>, <a href="hatvalues.html"><code>hatvalues</code></a>, <a href="influence.html"><code>influence</code></a>, <a href="dfbetas.html"><code>dfbetas</code></a>, <a href="render_infl.html"><code>render_infl</code></a></td></tr>
<tr><td><a href="topics/labbe.html"><code>labbe</code></a></td><td>L&#x27;Abbe Plots for &#x27;rma&#x27; Objects</td><td><a href="labbe.html"><code>labbe</code></a></td></tr>
<tr><td><a href="topics/leave1out.html"><code>leave1out</code></a></td><td>Leave-One-Out Diagnostics for &#x27;rma&#x27; Objects</td><td><a href="leave1out.html"><code>leave1out</code></a></td></tr>
<tr><td><a href="topics/llplot.html"><code>llplot</code></a></td><td>Plot of Likelihood Functions for Individual Studies</td><td><a href="llplot.html"><code>llplot</code></a></td></tr>
<tr><td><a href="topics/matreg.html"><code>matreg</code></a></td><td>Fit Regression Models based on a Correlation and Covariance Matrix</td><td><a href="matreg.html"><code>matreg</code></a></td></tr>
<tr><td><a href="topics/metafor-package.html"><code>metafor-package</code></a></td><td>metafor: A Meta-Analysis Package for Python</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/metafor.news.html"><code>metafor.news</code></a></td><td>Read News File of the Metafor Package</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/methods.anova.rma.html"><code>methods.anova.rma</code></a></td><td>Methods for &#x27;anova.rma&#x27; Objects</td><td><a href="as_data_frame_anova.html"><code>as_data_frame_anova</code></a>, <a href="as_data_frame_list_anova.html"><code>as_data_frame_list_anova</code></a>, <a href="as_data_frame.html"><code>as_data_frame</code></a></td></tr>
<tr><td><a href="topics/methods.confint.rma.html"><code>methods.confint.rma</code></a></td><td>Methods for confint.rma Objects</td><td><a href="as_data_frame_confint.html"><code>as_data_frame_confint</code></a>, <a href="as_data_frame_list_confint.html"><code>as_data_frame_list_confint</code></a></td></tr>
<tr><td><a href="topics/methods.deltamethod.html"><code>methods.deltamethod</code></a></td><td>Extract the Estimates and Variance-Covariance Matrix from deltamethod Objects</td><td><a href="coef_deltamethod.html"><code>coef_deltamethod</code></a>, <a href="vcov_deltamethod.html"><code>vcov_deltamethod</code></a></td></tr>
<tr><td><a href="topics/methods.escalc.html"><code>methods.escalc</code></a></td><td>Methods for &#x27;escalc&#x27; Objects</td><td><a href="getitem_escalc.html"><code>getitem_escalc</code></a>, <a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a>, <a href="cbind_escalc.html"><code>cbind_escalc</code></a>, <a href="rbind_escalc.html"><code>rbind_escalc</code></a>, <a href="head_escalc.html"><code>head_escalc</code></a>, <a href="cbind.html"><code>cbind</code></a>, <a href="rbind.html"><code>rbind</code></a></td></tr>
<tr><td><a href="topics/methods.list.rma.html"><code>methods.list.rma</code></a></td><td>Methods for &#x27;list.rma&#x27; Objects</td><td><a href="subset_list_rma.html"><code>subset_list_rma</code></a>, <a href="set_list_rma.html"><code>set_list_rma</code></a>, <a href="head_list_rma.html"><code>head_list_rma</code></a>, <a href="tail_list_rma.html"><code>tail_list_rma</code></a>, <a href="as_data_frame_list_rma.html"><code>as_data_frame_list_rma</code></a>, <a href="as_matrix_list_rma.html"><code>as_matrix_list_rma</code></a>, <a href="as_matrix.html"><code>as_matrix</code></a>, <a href="head.html"><code>head</code></a>, <a href="tail.html"><code>tail</code></a></td></tr>
<tr><td><a href="topics/methods.matreg.html"><code>methods.matreg</code></a></td><td>Extractor Functions for Matreg Objects</td><td><a href="confint_matreg.html"><code>confint_matreg</code></a>, <a href="format_confint_matreg.html"><code>format_confint_matreg</code></a>, <a href="print_confint_matreg.html"><code>print_confint_matreg</code></a>, <a href="sigma.html"><code>sigma</code></a></td></tr>
<tr><td><a href="topics/methods.vcovmat.html"><code>methods.vcovmat</code></a></td><td>Methods for &#x27;vcovmat&#x27; Objects</td><td><a href="subset_vcovmat.html"><code>subset_vcovmat</code></a>, <a href="format_vcovmat.html"><code>format_vcovmat</code></a></td></tr>
<tr><td><a href="topics/methods.vif.rma.html"><code>methods.vif.rma</code></a></td><td>Methods for &#x27;vif.rma&#x27; Objects</td><td><a href="as_data_frame_vif.html"><code>as_data_frame_vif</code></a></td></tr>
<tr><td><a href="topics/mfopt.html"><code>mfopt</code></a></td><td>Getting and Setting Package Options</td><td><a href="getmfopt.html"><code>getmfopt</code></a>, <a href="setmfopt.html"><code>setmfopt</code></a></td></tr>
<tr><td><a href="topics/misc-models.html"><code>misc-models</code></a></td><td>Fixed-Effects and Random-Effects Models in Meta-Analysis</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/misc-options.html"><code>misc-options</code></a></td><td>Miscellaneous Options and Features</td><td><a href="get_digits.html"><code>get_digits</code></a>, <a href="space_on.html"><code>space_on</code></a></td></tr>
<tr><td><a href="topics/misc-recs.html"><code>misc-recs</code></a></td><td>Some Recommended Practices</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/model.matrix.rma.html"><code>model.matrix.rma</code></a></td><td>Extract the Model Matrix from &#x27;rma&#x27; Objects</td><td><a href="model_matrix.html"><code>model_matrix</code></a>, <a href="model_matrix_rma.html"><code>model_matrix_rma</code></a></td></tr>
<tr><td><a href="topics/pairmat.html"><code>pairmat</code></a></td><td>Construct a Pairwise Contrast Matrix for &#x27;rma&#x27; Objects</td><td><a href="pairmat.html"><code>pairmat</code></a></td></tr>
<tr><td><a href="topics/permutest.html"><code>permutest</code></a></td><td>Permutation Tests for &#x27;rma.uni&#x27; Objects</td><td><a href="permutest.html"><code>permutest</code></a>, <a href="permutest_ls.html"><code>permutest_ls</code></a></td></tr>
<tr><td><a href="topics/plot.cumul.rma.html"><code>plot.cumul.rma</code></a></td><td>Plot Method for &#x27;cumul.rma&#x27; Objects</td><td><a href="plot_cumul.html"><code>plot_cumul</code></a></td></tr>
<tr><td><a href="topics/plot.gosh.rma.html"><code>plot.gosh.rma</code></a></td><td>Plot Method for gosh.rma Objects</td><td><a href="plot_gosh.html"><code>plot_gosh</code></a></td></tr>
<tr><td><a href="topics/plot.infl.rma.uni.html"><code>plot.infl.rma.uni</code></a></td><td>Plot Method for &#x27;infl.rma.uni&#x27; Objects</td><td><a href="plot_infl.html"><code>plot_infl</code></a></td></tr>
<tr><td><a href="topics/plot.permutest.rma.uni.html"><code>plot.permutest.rma.uni</code></a></td><td>Plot Method for &#x27;permutest.rma.uni&#x27; Objects</td><td><a href="plot_permutest.html"><code>plot_permutest</code></a></td></tr>
<tr><td><a href="topics/plot.rma.html"><code>plot.rma</code></a></td><td>Plot Method for Fitted Models</td><td><a href="plot_rma.html"><code>plot_rma</code></a>, <a href="plot_rma_mv.html"><code>plot_rma_mv</code></a>, <a href="plot_rma_glmm.html"><code>plot_rma_glmm</code></a>, <a href="plot.html"><code>plot</code></a></td></tr>
<tr><td><a href="topics/plot.rma.uni.selmodel.html"><code>plot.rma.uni.selmodel</code></a></td><td>Plot Method for Selection Model Objects</td><td><a href="plot_selmodel.html"><code>plot_selmodel</code></a></td></tr>
<tr><td><a href="topics/plot.vif.rma.html"><code>plot.vif.rma</code></a></td><td>Plot Method for &#x27;vif.rma&#x27; Objects</td><td><a href="plot_vif.html"><code>plot_vif</code></a></td></tr>
<tr><td><a href="topics/predict.matreg.html"><code>predict.matreg</code></a></td><td>Predicted Values for &#x27;matreg&#x27; Objects</td><td><a href="predict_matreg.html"><code>predict_matreg</code></a>, <a href="format_predict_matreg.html"><code>format_predict_matreg</code></a>, <a href="print_predict_matreg.html"><code>print_predict_matreg</code></a></td></tr>
<tr><td><a href="topics/predict.rma.html"><code>predict.rma</code></a></td><td>Predicted Values for &#x27;rma&#x27; Objects</td><td><a href="predict.html"><code>predict</code></a></td></tr>
<tr><td><a href="topics/print.anova.rma.html"><code>print.anova.rma</code></a></td><td>Print Methods for &#x27;anova.rma&#x27; and &#x27;list.anova.rma&#x27; Objects</td><td><a href="format_list_anova.html"><code>format_list_anova</code></a>, <a href="print_list_anova.html"><code>print_list_anova</code></a></td></tr>
<tr><td><a href="topics/print.confint.rma.html"><code>print.confint.rma</code></a></td><td>Print Methods for &#x27;confint.rma&#x27; and &#x27;list.confint.rma&#x27; Objects</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/print.deltamethod.html"><code>print.deltamethod</code></a></td><td>Print Method for &#x27;deltamethod&#x27; Objects</td><td><a href="render_deltamethod.html"><code>render_deltamethod</code></a>, <a href="print_deltamethod.html"><code>print_deltamethod</code></a></td></tr>
<tr><td><a href="topics/print.escalc.html"><code>print.escalc</code></a></td><td>Print and Summary Methods for &#x27;escalc&#x27; Objects</td><td><a href="summary_escalc.html"><code>summary_escalc</code></a>, <a href="print_escalc.html"><code>print_escalc</code></a>, <a href="format_escalc.html"><code>format_escalc</code></a>, <a href="summary.html"><code>summary</code></a></td></tr>
<tr><td><a href="topics/print.fsn.html"><code>print.fsn</code></a></td><td>Print Method for &#x27;fsn&#x27; Objects</td><td><a href="render_fsn.html"><code>render_fsn</code></a></td></tr>
<tr><td><a href="topics/print.gosh.rma.html"><code>print.gosh.rma</code></a></td><td>Print Method for &#x27;gosh.rma&#x27; Objects</td><td><a href="render_gosh.html"><code>render_gosh</code></a></td></tr>
<tr><td><a href="topics/print.hc.rma.uni.html"><code>print.hc.rma.uni</code></a></td><td>Print Method for &#x27;hc.rma.uni&#x27; Objects</td><td><a href="render_hc.html"><code>render_hc</code></a></td></tr>
<tr><td><a href="topics/print.list.rma.html"><code>print.list.rma</code></a></td><td>Print Method for &#x27;list.rma&#x27; Objects</td><td><span class="small">none</span></td></tr>
<tr><td><a href="topics/print.matreg.html"><code>print.matreg</code></a></td><td>Print and Summary Methods for &#x27;matreg&#x27; Objects</td><td><a href="summary_matreg.html"><code>summary_matreg</code></a>, <a href="format_matreg.html"><code>format_matreg</code></a>, <a href="format_summary_matreg.html"><code>format_summary_matreg</code></a>, <a href="print_matreg.html"><code>print_matreg</code></a></td></tr>
<tr><td><a href="topics/print.permutest.rma.uni.html"><code>print.permutest.rma.uni</code></a></td><td>Print Method for &#x27;permutest.rma.uni&#x27; Objects</td><td><a href="render_permutest.html"><code>render_permutest</code></a></td></tr>
<tr><td><a href="topics/print.ranktest.rma.html"><code>print.ranktest.rma</code></a></td><td>Print Method for &#x27;ranktest&#x27; Objects</td><td><a href="render_ranktest.html"><code>render_ranktest</code></a></td></tr>
<tr><td><a href="topics/print.regtest.rma.html"><code>print.regtest.rma</code></a></td><td>Print Method for &#x27;regtest&#x27; Objects</td><td><a href="render_regtest.html"><code>render_regtest</code></a></td></tr>
<tr><td><a href="topics/print.rma.html"><code>print.rma</code></a></td><td>Print and Summary Methods for &#x27;rma&#x27; Objects</td><td><a href="render_rma_mv.html"><code>render_rma_mv</code></a>, <a href="render_summary_rma_mv.html"><code>render_summary_rma_mv</code></a>, <a href="render_selmodel.html"><code>render_selmodel</code></a></td></tr>
<tr><td><a href="topics/profile.rma.html"><code>profile.rma</code></a></td><td>Profile Likelihood Plots for &#x27;rma&#x27; Objects</td><td><a href="plot_profile.html"><code>plot_profile</code></a>, <a href="profile.html"><code>profile</code></a>, <a href="profile_rma_ls.html"><code>profile_rma_ls</code></a>, <a href="profile_selmodel.html"><code>profile_selmodel</code></a>, <a href="render_profile.html"><code>render_profile</code></a></td></tr>
<tr><td><a href="topics/qqnorm.rma.html"><code>qqnorm.rma</code></a></td><td>Normal QQ Plots for &#x27;rma&#x27; Objects</td><td><a href="qqnorm.html"><code>qqnorm</code></a>, <a href="qqnorm_rma_mv.html"><code>qqnorm_rma_mv</code></a>, <a href="qqnorm_rma_glmm.html"><code>qqnorm_rma_glmm</code></a></td></tr>
<tr><td><a href="topics/radial.html"><code>radial</code></a></td><td>Radial Plots for &#x27;rma&#x27; Objects</td><td><a href="radial.html"><code>radial</code></a></td></tr>
<tr><td><a href="topics/ranef.html"><code>ranef</code></a></td><td>Best Linear Unbiased Predictions for &#x27;rma.uni&#x27; and &#x27;rma.mv&#x27; Objects</td><td><a href="ranef.html"><code>ranef</code></a>, <a href="ranef_mv.html"><code>ranef_mv</code></a></td></tr>
<tr><td><a href="topics/ranktest.html"><code>ranktest</code></a></td><td>Rank Correlation Test for Funnel Plot Asymmetry</td><td><a href="ranktest.html"><code>ranktest</code></a></td></tr>
<tr><td><a href="topics/rcalc.html"><code>rcalc</code></a></td><td>Calculate the Variance-Covariance of Dependent Correlation Coefficients</td><td><a href="rcalc.html"><code>rcalc</code></a></td></tr>
<tr><td><a href="topics/regplot.html"><code>regplot</code></a></td><td>Scatter Plots / Bubble Plots</td><td><a href="regplot.html"><code>regplot</code></a>, <a href="points_regplot.html"><code>points_regplot</code></a>, <a href="points.html"><code>points</code></a></td></tr>
<tr><td><a href="topics/regtest.html"><code>regtest</code></a></td><td>Regression Test for Funnel Plot Asymmetry</td><td><a href="regtest.html"><code>regtest</code></a></td></tr>
<tr><td><a href="topics/replmiss.html"><code>replmiss</code></a></td><td>Replace Missing Values in a Vector</td><td><a href="replmiss.html"><code>replmiss</code></a></td></tr>
<tr><td><a href="topics/reporter.html"><code>reporter</code></a></td><td>Dynamically Generated Analysis Reports for &#x27;rma.uni&#x27; Objects</td><td><a href="reporter.html"><code>reporter</code></a>, <a href="reporter_rmd.html"><code>reporter_rmd</code></a></td></tr>
<tr><td><a href="topics/residuals.rma.html"><code>residuals.rma</code></a></td><td>Residual Values based on &#x27;rma&#x27; Objects</td><td><a href="rstandard.html"><code>rstandard</code></a>, <a href="rstudent.html"><code>rstudent</code></a>, <a href="residuals.html"><code>residuals</code></a>, <a href="residuals_mv.html"><code>residuals_mv</code></a></td></tr>
<tr><td><a href="topics/rma.glmm.html"><code>rma.glmm</code></a></td><td>Meta-Analysis via Generalized Linear (Mixed-Effects) Models</td><td><a href="rma_glmm.html"><code>rma_glmm</code></a></td></tr>
<tr><td><a href="topics/rma.mh.html"><code>rma.mh</code></a></td><td>Meta-Analysis via the Mantel-Haenszel Method</td><td><a href="rma_mh.html"><code>rma_mh</code></a></td></tr>
<tr><td><a href="topics/rma.mv.html"><code>rma.mv</code></a></td><td>Meta-Analysis via Multivariate/Multilevel Linear (Mixed-Effects) Models</td><td><a href="rma_mv.html"><code>rma_mv</code></a></td></tr>
<tr><td><a href="topics/rma.peto.html"><code>rma.peto</code></a></td><td>Meta-Analysis via Peto&#x27;s Method</td><td><a href="rma_peto.html"><code>rma_peto</code></a></td></tr>
<tr><td><a href="topics/rma.uni.html"><code>rma.uni</code></a></td><td>Meta-Analysis via Linear (Mixed-Effects) Models</td><td><a href="rma.html"><code>rma</code></a>, <a href="rma_uni.html"><code>rma_uni</code></a></td></tr>
<tr><td><a href="topics/robust.html"><code>robust</code></a></td><td>Cluster-Robust Tests and Confidence Intervals for &#x27;rma&#x27; Objects</td><td><a href="robust.html"><code>robust</code></a></td></tr>
<tr><td><a href="topics/se.html"><code>se</code></a></td><td>Extract the Standard Errors from Fitted Models</td><td><a href="se.html"><code>se</code></a>, <a href="se_default.html"><code>se_default</code></a>, <a href="se_rma.html"><code>se_rma</code></a></td></tr>
<tr><td><a href="topics/selmodel.html"><code>selmodel</code></a></td><td>Selection Models</td><td><a href="selmodel.html"><code>selmodel</code></a></td></tr>
<tr><td><a href="topics/simulate.rma.html"><code>simulate.rma</code></a></td><td>Simulate Method for &#x27;rma&#x27; Objects</td><td><a href="simulate_rma.html"><code>simulate_rma</code></a>, <a href="simulate.html"><code>simulate</code></a></td></tr>
<tr><td><a href="topics/tes.html"><code>tes</code></a></td><td>Test of Excess Significance</td><td><a href="tes.html"><code>tes</code></a>, <a href="render_tes.html"><code>render_tes</code></a></td></tr>
<tr><td><a href="topics/to.long.html"><code>to.long</code></a></td><td>Convert Data from Vector to Long Format</td><td><a href="to_long.html"><code>to_long</code></a></td></tr>
<tr><td><a href="topics/to.table.html"><code>to.table</code></a></td><td>Convert Data from Vector to Table Format</td><td><a href="to_table.html"><code>to_table</code></a></td></tr>
<tr><td><a href="topics/to.wide.html"><code>to.wide</code></a></td><td>Convert Data from a Long to a Wide Format</td><td><a href="to_wide.html"><code>to_wide</code></a></td></tr>
<tr><td><a href="topics/transf.html"><code>transf</code></a></td><td>Transformation Functions</td><td><a href="transf_abt.html"><code>transf_abt</code></a>, <a href="transf_ahw.html"><code>transf_ahw</code></a>, <a href="transf_arcsin.html"><code>transf_arcsin</code></a>, <a href="transf_clestod.html"><code>transf_clestod</code></a>, <a href="transf_dtobesd.html"><code>transf_dtobesd</code></a>, <a href="transf_dtocles.html"><code>transf_dtocles</code></a>, <a href="transf_dtocles_int.html"><code>transf_dtocles_int</code></a>, <a href="transf_dtocliffd.html"><code>transf_dtocliffd</code></a>, <a href="transf_dtolnor_logis.html"><code>transf_dtolnor_logis</code></a>, <a href="transf_dtolnor_norm.html"><code>transf_dtolnor_norm</code></a>, <a href="transf_dtomd.html"><code>transf_dtomd</code></a>, <a href="transf_dtoovl.html"><code>transf_dtoovl</code></a>, <a href="transf_dtorbis.html"><code>transf_dtorbis</code></a>, <a href="transf_dtorpb.html"><code>transf_dtorpb</code></a>, <a href="transf_dtou1.html"><code>transf_dtou1</code></a>, <a href="transf_dtou2.html"><code>transf_dtou2</code></a>, <a href="transf_dtou3.html"><code>transf_dtou3</code></a>, <a href="transf_exp_int.html"><code>transf_exp_int</code></a>, <a href="transf_exp_mode.html"><code>transf_exp_mode</code></a>, <a href="transf_iabt.html"><code>transf_iabt</code></a>, <a href="transf_iabt_int.html"><code>transf_iabt_int</code></a>, <a href="transf_iabt_mode.html"><code>transf_iabt_mode</code></a>, <a href="transf_iahw.html"><code>transf_iahw</code></a>, <a href="transf_iahw_int.html"><code>transf_iahw_int</code></a>, <a href="transf_iahw_mode.html"><code>transf_iahw_mode</code></a>, <a href="transf_iarcsin.html"><code>transf_iarcsin</code></a>, <a href="transf_iarcsin_int.html"><code>transf_iarcsin_int</code></a>, <a href="transf_iarcsin_mode.html"><code>transf_iarcsin_mode</code></a>, <a href="transf_iirft.html"><code>transf_iirft</code></a>, <a href="transf_ilogit.html"><code>transf_ilogit</code></a>, <a href="transf_ilogit_int.html"><code>transf_ilogit_int</code></a>, <a href="transf_ilogit_mode.html"><code>transf_ilogit_mode</code></a>, <a href="transf_ipft.html"><code>transf_ipft</code></a>, <a href="transf_ipft_hm.html"><code>transf_ipft_hm</code></a>, <a href="transf_iprobit.html"><code>transf_iprobit</code></a>, <a href="transf_iprobit_int.html"><code>transf_iprobit_int</code></a>, <a href="transf_iprobit_mode.html"><code>transf_iprobit_mode</code></a>, <a href="transf_irft.html"><code>transf_irft</code></a>, <a href="transf_isqrt.html"><code>transf_isqrt</code></a>, <a href="transf_lnortod_logis.html"><code>transf_lnortod_logis</code></a>, <a href="transf_lnortod_norm.html"><code>transf_lnortod_norm</code></a>, <a href="transf_lnortord.html"><code>transf_lnortord</code></a>, <a href="transf_lnortorr.html"><code>transf_lnortorr</code></a>, <a href="transf_lnortortet_digby.html"><code>transf_lnortortet_digby</code></a>, <a href="transf_lnortortet_pearson.html"><code>transf_lnortortet_pearson</code></a>, <a href="transf_logit.html"><code>transf_logit</code></a>, <a href="transf_pft.html"><code>transf_pft</code></a>, <a href="transf_probit.html"><code>transf_probit</code></a>, <a href="transf_r2toz.html"><code>transf_r2toz</code></a>, <a href="transf_rpbtod.html"><code>transf_rpbtod</code></a>, <a href="transf_rpbtorbis.html"><code>transf_rpbtorbis</code></a>, <a href="transf_rtod.html"><code>transf_rtod</code></a>, <a href="transf_rtorpb.html"><code>transf_rtorpb</code></a>, <a href="transf_rtoz.html"><code>transf_rtoz</code></a>, <a href="transf_ztor.html"><code>transf_ztor</code></a>, <a href="transf_ztor2.html"><code>transf_ztor2</code></a>, <a href="transf_ztor_int.html"><code>transf_ztor_int</code></a>, <a href="transf_ztor_mode.html"><code>transf_ztor_mode</code></a></td></tr>
<tr><td><a href="topics/trimfill.html"><code>trimfill</code></a></td><td>Trim and Fill Analysis for &#x27;rma.uni&#x27; Objects</td><td><a href="trimfill.html"><code>trimfill</code></a></td></tr>
<tr><td><a href="topics/update.rma.html"><code>update.rma</code></a></td><td>Model Updating for &#x27;rma&#x27; Objects</td><td><a href="update_rma.html"><code>update_rma</code></a>, <a href="fit_call.html"><code>fit_call</code></a>, <a href="update.html"><code>update</code></a></td></tr>
<tr><td><a href="topics/vcalc.html"><code>vcalc</code></a></td><td>Construct or Approximate the Variance-Covariance Matrix of Dependent Effect Size Estimates</td><td><a href="vcalc.html"><code>vcalc</code></a></td></tr>
<tr><td><a href="topics/vcov.rma.html"><code>vcov.rma</code></a></td><td>Extract Various Types of Variance-Covariance Matrices from &#x27;rma&#x27; Objects</td><td><a href="vcov.html"><code>vcov</code></a>, <a href="as_vcovmat.html"><code>as_vcovmat</code></a>, <a href="vcov_mat.html"><code>vcov_mat</code></a></td></tr>
<tr><td><a href="topics/vec2mat.html"><code>vec2mat</code></a></td><td>Convert a Vector into a Square Matrix</td><td><a href="vec2mat.html"><code>vec2mat</code></a></td></tr>
<tr><td><a href="topics/vif.html"><code>vif</code></a></td><td>Variance Inflation Factors for &#x27;rma&#x27; Objects</td><td><a href="vif.html"><code>vif</code></a>, <a href="render_vif.html"><code>render_vif</code></a></td></tr>
<tr><td><a href="topics/weights.rma.html"><code>weights.rma</code></a></td><td>Compute Weights for &#x27;rma&#x27; Objects</td><td><a href="weights.html"><code>weights</code></a>, <a href="weights_mv.html"><code>weights_mv</code></a></td></tr>
</tbody></table>
```

```{toctree}
:hidden:
:maxdepth: 1

escalc
Escalc-class
NA
IMPLEMENTED
AttrArray
new_escalc
default_digits
copy_escalc
getitem_escalc
dollar_assign_escalc
cbind_escalc
rbind_escalc
summary_escalc
aggregate_escalc
print_escalc
format_escalc
head_escalc
escalc_info
register_escalc_methods
unregister_escalc_methods
transf_abt
transf_ahw
transf_arcsin
transf_clestod
transf_dtobesd
transf_dtocles
transf_dtocles_int
transf_dtocliffd
transf_dtolnor_logis
transf_dtolnor_norm
transf_dtomd
transf_dtoovl
transf_dtorbis
transf_dtorpb
transf_dtou1
transf_dtou2
transf_dtou3
transf_exp_int
transf_exp_mode
transf_iabt
transf_iabt_int
transf_iabt_mode
transf_iahw
transf_iahw_int
transf_iahw_mode
transf_iarcsin
transf_iarcsin_int
transf_iarcsin_mode
transf_iirft
transf_ilogit
transf_ilogit_int
transf_ilogit_mode
transf_ipft
transf_ipft_hm
transf_iprobit
transf_iprobit_int
transf_iprobit_mode
transf_irft
transf_isqrt
transf_lnortod_logis
transf_lnortod_norm
transf_lnortord
transf_lnortorr
transf_lnortortet_digby
transf_lnortortet_pearson
transf_logit
transf_pft
transf_probit
transf_r2toz
transf_rpbtod
transf_rpbtorbis
transf_rtod
transf_rtorpb
transf_rtoz
transf_ztor
transf_ztor2
transf_ztor_int
transf_ztor_mode
conv_2x2
conv_delta
conv_fivenum
conv_wald
fmtp
fmtp2
fmtt
fmtx
replmiss
dfround
NamedVector
RDataFrame
RStrVec
RFactor
RMatrix
to_long
to_table
to_wide
rcalc
blsplit
bldiag
RFrame
Factor
RArray
RSparse
RList
RmaLs
RmaUni
rma
rma_uni
anova
blup
confint
cooks_distance
fitstats
hatvalues
influence
leave1out
predict
ranef
rstandard
rstudent
rma_mh
rma_peto
vcalc
RmaMv
rma_mv
robust
RmaGlmm
rma_glmm
forest
funnel
permutest
selmodel
weights
residuals
vcov
df_residual
nobs
coef
fitted
logLik
deviance
AIC
BIC
dfbetas
ListRma
NamedVec
RmaMh
RmaPeto
model_matrix
radial
labbe
baujat
llplot
qqnorm
regplot
addpoly
gosh
plot_gosh
plot_rma
plot_infl
plot_cumul
plot_profile
cumul
trimfill
regtest
ranktest
fsn
tes
hc
hettest
vif
profile
permutest_ls
profile_rma_ls
profile_selmodel
matreg
Matreg-class
getmfopt
setmfopt
get_digits
space_on
emmprep
EmmGrid
reporter
reporter_rmd
load_metadat
list_metadat
load_dataset
list_datasets
dataset_info
vcv_phylo
MetaforWarning
contrmat
pairmat
vec2mat
cmicalc
deltamethod
DeltaMethod-class
coef_deltamethod
vcov_deltamethod
render_deltamethod
print_deltamethod
se
se_default
se_rma
formula_rma
model_matrix_rma
update_rma
simulate_rma
update_formula
deparse_formula
fit_call
RmaCall
rnorm
subset_list_rma
set_list_rma
head_list_rma
tail_list_rma
as_data_frame_list_rma
as_matrix_list_rma
as_vcovmat
vcov_mat
subset_vcovmat
format_vcovmat
as_data_frame_anova
as_data_frame_list_anova
format_list_anova
print_list_anova
as_data_frame_confint
as_data_frame_list_confint
as_data_frame_vif
as_data_frame
as_matrix
summary_matreg
format_matreg
format_summary_matreg
print_matreg
confint_matreg
format_confint_matreg
print_confint_matreg
predict_matreg
format_predict_matreg
print_predict_matreg
SummaryMatreg
ConfintMatreg
PredictMatreg
render_rma_mv
render_summary_rma_mv
abbreviate
confint_rma_mv
ConfintMvError
ranef_mv
weights_mv
residuals_mv
anova_mv
cooks_distance_mv
dfbetas_mv
render_fsn
render_regtest
render_ranktest
render_tes
render_hc
render_hettest
render_vif
render_infl
render_bias_result
render_permutest
render_gosh
render_profile
render_selmodel
format_real
confint_selmodel
plot_selmodel
SelmodelCIError
plot_permutest
plot_vif
points_regplot
plot_rma_mv
plot_rma_glmm
qqnorm_rma_mv
qqnorm_rma_glmm
get_na_action
set_na_action
sigma
model_matrix_rhs
formula
update
summary
plot
head
tail
aggregate
cbind
rbind
points
simulate
```
