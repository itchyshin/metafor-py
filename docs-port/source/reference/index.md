# Reference

```{raw} html
<p>Python: <code>import metafor</code>, then call functions as <code>metafor.name(...)</code>. Julia: <code>using Metafor</code>, then call <code>name(...)</code>.</p>
<div class="note"><p><strong>Start here.</strong> The six names most people need first:</p><ul><li><a href="escalc.html"><code>escalc</code></a>: turn reported numbers into effect sizes and variances.</li><li><a href="rma_uni.html"><code>rma_uni</code></a>: fit the meta-analysis model.</li><li><a href="predict.html"><code>predict</code></a>: estimates and prediction intervals from a fitted model.</li><li><a href="confint.html"><code>confint</code></a>: confidence intervals for tau^2 and the heterogeneity measures.</li><li><a href="forest.html"><code>forest</code></a>: draw a forest plot.</li><li><a href="leave1out.html"><code>leave1out</code></a>: check whether one study drives the result.</li></ul><p class="small">Badge colours below: green = Measured (tolerance, case counts and no gaps recorded), amber = Measured with gaps or Recorded as matching R (details below) (the badge wording says which; one rule gives it on every page), red = NOT VERIFIED means this function&#x27;s output has not yet been compared with R&#x27;s, so treat its results as unchecked.</p></div>
<p>187 exported names of <code>metafor</code> for Python (163 functions, 2 constants, 22 types), grouped in the 12 sections of R <code>metafor</code>'s <code>_pkgdown.yml</code> plus the section <em>Python-side types and helpers</em> (names that have no R counterpart) and a last section, <em>Data types</em> (containers). Each name is listed once, in the section of its main R topic. </p>
<p class="note">Section mapping source: R <code>metafor</code> commit 0031b3ea9d76a38fde69961af957a3fe16f40c1a (directory name of the extracted source archive); DESCRIPTION Version 5.3-4; <code>_pkgdown.yml</code> sha256 <code>5cf9b29dbc13</code>, topics resolved to Rd files through the <code>\alias{}</code> entries of the pinned <code>man/*.Rd</code>. The same mapping file is used by the Julia site. Not independently checked against GitHub (no network use); see the project notes in the repository.</p>
<ul class="toc-list"><li><a href="#package-introduction">Package Introduction</a> (0)</li>
<li><a href="#effect-sizes-outcome-measures-data-prep">Effect Sizes / Outcome Measures / Data Prep</a> (7)</li>
<li><a href="#model-fitting">Model Fitting</a> (6)</li>
<li><a href="#plots-figures">Plots / Figures</a> (18)</li>
<li><a href="#publication-bias">Publication Bias</a> (7)</li>
<li><a href="#inference-methods">Inference Methods</a> (15)</li>
<li><a href="#model-diagnostics">Model Diagnostics</a> (10)</li>
<li><a href="#print-methods">Print Methods</a> (3)</li>
<li><a href="#extractor-functions">Extractor Functions</a> (6)</li>
<li><a href="#convenience-functions">Convenience Functions</a> (75)</li>
<li><a href="#other-methods">Other Methods</a> (5)</li>
<li><a href="#miscellaneous-documentation">Miscellaneous Documentation</a> (0)</li>
<li><a href="#python-side-types-and-helpers">Python-side types and helpers</a> (13)</li><li><a href="#data-types">Data types</a> (22)</li></ul>
```

## Package Introduction

```{raw} html
<p>Introduction to the package.</p><p class="note">No exported Python name falls in this section.</p>
```

## Effect Sizes / Outcome Measures / Data Prep

```{raw} html
<p>Functions to compute various types of effect sizes / outcome measures and for data preparation.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="escalc.html"><code>escalc</code></a></td><td>escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="conv_2x2.html"><code>conv_2x2</code></a></td><td>conv.2x2</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="conv_delta.html"><code>conv_delta</code></a></td><td>conv.delta</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="conv_fivenum.html"><code>conv_fivenum</code></a></td><td>conv.fivenum</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="conv_wald.html"><code>conv_wald</code></a></td><td>conv.wald</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rcalc.html"><code>rcalc</code></a></td><td>rcalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="vcalc.html"><code>vcalc</code></a></td><td>vcalc</td><td><span class="badge ok" title="Measured">Measured</span></td></tr>
</tbody></table>
```

## Model Fitting

```{raw} html
<p>Main model fitting functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="rma.html"><code>rma</code></a></td><td>rma</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="rma_uni.html"><code>rma_uni</code></a></td><td>rma.uni</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="rma_mh.html"><code>rma_mh</code></a></td><td>rma.mh</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rma_peto.html"><code>rma_peto</code></a></td><td>rma.peto</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rma_mv.html"><code>rma_mv</code></a></td><td>rma.mv</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rma_glmm.html"><code>rma_glmm</code></a></td><td>rma.glmm</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
</tbody></table>
```

## Plots / Figures

```{raw} html
<p>Functions for creating various types of plots and figures.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="forest.html"><code>forest</code></a></td><td>forest, forest.cumul.rma, forest.default, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="funnel.html"><code>funnel</code></a></td><td>funnel, funnel.default, funnel.rma</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="radial.html"><code>radial</code></a></td><td>radial, radial.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="labbe.html"><code>labbe</code></a></td><td>labbe, labbe.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="baujat.html"><code>baujat</code></a></td><td>baujat, baujat.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="llplot.html"><code>llplot</code></a></td><td>llplot</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="qqnorm.html"><code>qqnorm</code></a></td><td>qqnorm.rma.glmm, qqnorm.rma.mh, qqnorm.rma.mv, ...</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="regplot.html"><code>regplot</code></a></td><td>regplot, regplot.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="addpoly.html"><code>addpoly</code></a></td><td>addpoly, addpoly.default, addpoly.predict.rma, ...</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="gosh.html"><code>gosh</code></a></td><td>gosh, gosh.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="plot_gosh.html"><code>plot_gosh</code></a></td><td>plot.gosh.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="plot_rma.html"><code>plot_rma</code></a></td><td>plot.rma</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="plot_infl.html"><code>plot_infl</code></a></td><td>plot.infl.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="plot_cumul.html"><code>plot_cumul</code></a></td><td>plot.cumul.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="plot_profile.html"><code>plot_profile</code></a></td><td>plot.profile.rma</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="profile.html"><code>profile</code></a></td><td>profile.rma.uni, profile.rma.mv</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="profile_rma_ls.html"><code>profile_rma_ls</code></a></td><td>profile.rma.ls</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="profile_selmodel.html"><code>profile_selmodel</code></a></td><td>profile.rma.uni.selmodel</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Publication Bias

```{raw} html
<p>Functions for detecting, assessing the impact of, and correcting for publication bias (funnel plot asymmetry / small-study effects).</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="selmodel.html"><code>selmodel</code></a></td><td>selmodel, selmodel.rma.uni</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="trimfill.html"><code>trimfill</code></a></td><td>trimfill, trimfill.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="regtest.html"><code>regtest</code></a></td><td>regtest</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="ranktest.html"><code>ranktest</code></a></td><td>ranktest</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fsn.html"><code>fsn</code></a></td><td>fsn</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="tes.html"><code>tes</code></a></td><td>tes</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="hc.html"><code>hc</code></a></td><td>hc, hc.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Inference Methods

```{raw} html
<p>Functions for drawing inferences based on meta-analytic models and for assessing the model fit.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="anova.html"><code>anova</code></a></td><td>anova.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="blup.html"><code>blup</code></a></td><td>blup, blup.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="confint.html"><code>confint</code></a></td><td>confint.matreg, confint.rma.glmm, confint.rma.ls, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fitstats.html"><code>fitstats</code></a></td><td>fitstats, fitstats.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="predict.html"><code>predict</code></a></td><td>predict.matreg, predict.rma, predict.rma.ls</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="ranef.html"><code>ranef</code></a></td><td>ranef, ranef.rma.mv, ranef.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="robust.html"><code>robust</code></a></td><td>robust, robust.rma.mv, robust.rma.uni</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="permutest.html"><code>permutest</code></a></td><td>permutest, permutest.rma.ls, permutest.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="df_residual.html"><code>df_residual</code></a></td><td>df.residual.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="nobs.html"><code>nobs</code></a></td><td>nobs.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="fitted.html"><code>fitted</code></a></td><td>fitted.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="deviance.html"><code>deviance</code></a></td><td>deviance.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="cumul.html"><code>cumul</code></a></td><td>cumul, cumul.rma.mh, cumul.rma.peto, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="hettest.html"><code>hettest</code></a></td><td>hettest</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="permutest_ls.html"><code>permutest_ls</code></a></td><td>permutest.rma.ls</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Model Diagnostics

```{raw} html
<p>Functions for identifying outliers / influential studies, sensitivity analyses, and checking for multicollinearity.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="cooks_distance.html"><code>cooks_distance</code></a></td><td>cooks.distance.rma.mv, cooks.distance.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="hatvalues.html"><code>hatvalues</code></a></td><td>hatvalues.rma.mv, hatvalues.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="influence.html"><code>influence</code></a></td><td>influence.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="leave1out.html"><code>leave1out</code></a></td><td>leave1out, leave1out.rma.mh, leave1out.rma.peto, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rstandard.html"><code>rstandard</code></a></td><td>rstandard.rma.mh, rstandard.rma.mv, rstandard.rma.peto, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rstudent.html"><code>rstudent</code></a></td><td>rstudent.rma.mh, rstudent.rma.mv, rstudent.rma.peto, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="weights.html"><code>weights</code></a></td><td>weights.rma.glmm, weights.rma.mh, weights.rma.mv, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="residuals.html"><code>residuals</code></a></td><td>residuals.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="dfbetas.html"><code>dfbetas</code></a></td><td>dfbetas.rma.mv, dfbetas.rma.uni</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="vif.html"><code>vif</code></a></td><td>vif, vif.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Print Methods

```{raw} html
<p>Print methods.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="summary_escalc.html"><code>summary_escalc</code></a></td><td>summary.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="print_escalc.html"><code>print_escalc</code></a></td><td>print.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="format_escalc.html"><code>format_escalc</code></a></td><td>format.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Extractor Functions

```{raw} html
<p>Functions to extract various elements from model objects.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="vcov.html"><code>vcov</code></a></td><td>vcov.deltamethod, vcov.matreg, vcov.rma</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="coef.html"><code>coef</code></a></td><td>coef.deltamethod, coef.matreg, coef.permutest.rma.uni, ...</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="logLik.html"><code>logLik</code></a></td><td>logLik.matreg, logLik.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="AIC.html"><code>AIC</code></a></td><td>AIC.matreg, AIC.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="BIC.html"><code>BIC</code></a></td><td>BIC.matreg, BIC.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="model_matrix.html"><code>model_matrix</code></a></td><td>model.matrix.rma</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
</tbody></table>
```

## Convenience Functions

```{raw} html
<p>Miscellaneous convenience functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="aggregate_escalc.html"><code>aggregate_escalc</code></a></td><td>aggregate.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_abt.html"><code>transf_abt</code></a></td><td>transf.abt</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ahw.html"><code>transf_ahw</code></a></td><td>transf.ahw</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_arcsin.html"><code>transf_arcsin</code></a></td><td>transf.arcsin</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_clestod.html"><code>transf_clestod</code></a></td><td>transf.clestod</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtobesd.html"><code>transf_dtobesd</code></a></td><td>transf.dtobesd</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtocles.html"><code>transf_dtocles</code></a></td><td>transf.dtocles</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtocles_int.html"><code>transf_dtocles_int</code></a></td><td>transf.dtocles.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtocliffd.html"><code>transf_dtocliffd</code></a></td><td>transf.dtocliffd</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtolnor_logis.html"><code>transf_dtolnor_logis</code></a></td><td>transf.dtolnor.logis</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtolnor_norm.html"><code>transf_dtolnor_norm</code></a></td><td>transf.dtolnor.norm</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtomd.html"><code>transf_dtomd</code></a></td><td>transf.dtomd</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtoovl.html"><code>transf_dtoovl</code></a></td><td>transf.dtoovl</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtorbis.html"><code>transf_dtorbis</code></a></td><td>transf.dtorbis</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtorpb.html"><code>transf_dtorpb</code></a></td><td>transf.dtorpb</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtou1.html"><code>transf_dtou1</code></a></td><td>transf.dtou1</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtou2.html"><code>transf_dtou2</code></a></td><td>transf.dtou2</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_dtou3.html"><code>transf_dtou3</code></a></td><td>transf.dtou3</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_exp_int.html"><code>transf_exp_int</code></a></td><td>transf.exp.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_exp_mode.html"><code>transf_exp_mode</code></a></td><td>transf.exp.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iabt.html"><code>transf_iabt</code></a></td><td>transf.iabt</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iabt_int.html"><code>transf_iabt_int</code></a></td><td>transf.iabt.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iabt_mode.html"><code>transf_iabt_mode</code></a></td><td>transf.iabt.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iahw.html"><code>transf_iahw</code></a></td><td>transf.iahw</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iahw_int.html"><code>transf_iahw_int</code></a></td><td>transf.iahw.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iahw_mode.html"><code>transf_iahw_mode</code></a></td><td>transf.iahw.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iarcsin.html"><code>transf_iarcsin</code></a></td><td>transf.iarcsin</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iarcsin_int.html"><code>transf_iarcsin_int</code></a></td><td>transf.iarcsin.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iarcsin_mode.html"><code>transf_iarcsin_mode</code></a></td><td>transf.iarcsin.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iirft.html"><code>transf_iirft</code></a></td><td>transf.iirft</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ilogit.html"><code>transf_ilogit</code></a></td><td>transf.ilogit</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ilogit_int.html"><code>transf_ilogit_int</code></a></td><td>transf.ilogit.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ilogit_mode.html"><code>transf_ilogit_mode</code></a></td><td>transf.ilogit.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ipft.html"><code>transf_ipft</code></a></td><td>transf.ipft</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ipft_hm.html"><code>transf_ipft_hm</code></a></td><td>transf.ipft.hm</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iprobit.html"><code>transf_iprobit</code></a></td><td>transf.iprobit</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iprobit_int.html"><code>transf_iprobit_int</code></a></td><td>transf.iprobit.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_iprobit_mode.html"><code>transf_iprobit_mode</code></a></td><td>transf.iprobit.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_irft.html"><code>transf_irft</code></a></td><td>transf.irft</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_isqrt.html"><code>transf_isqrt</code></a></td><td>transf.isqrt</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortod_logis.html"><code>transf_lnortod_logis</code></a></td><td>transf.lnortod.logis</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortod_norm.html"><code>transf_lnortod_norm</code></a></td><td>transf.lnortod.norm</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortord.html"><code>transf_lnortord</code></a></td><td>transf.lnortord</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortorr.html"><code>transf_lnortorr</code></a></td><td>transf.lnortorr</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortortet_digby.html"><code>transf_lnortortet_digby</code></a></td><td>transf.lnortortet.digby</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_lnortortet_pearson.html"><code>transf_lnortortet_pearson</code></a></td><td>transf.lnortortet.pearson</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_logit.html"><code>transf_logit</code></a></td><td>transf.logit</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_pft.html"><code>transf_pft</code></a></td><td>transf.pft</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_probit.html"><code>transf_probit</code></a></td><td>transf.probit</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_r2toz.html"><code>transf_r2toz</code></a></td><td>transf.r2toz</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_rpbtod.html"><code>transf_rpbtod</code></a></td><td>transf.rpbtod</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_rpbtorbis.html"><code>transf_rpbtorbis</code></a></td><td>transf.rpbtorbis</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_rtod.html"><code>transf_rtod</code></a></td><td>transf.rtod</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_rtorpb.html"><code>transf_rtorpb</code></a></td><td>transf.rtorpb</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_rtoz.html"><code>transf_rtoz</code></a></td><td>transf.rtoz</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ztor.html"><code>transf_ztor</code></a></td><td>transf.ztor</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ztor2.html"><code>transf_ztor2</code></a></td><td>transf.ztor2</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ztor_int.html"><code>transf_ztor_int</code></a></td><td>transf.ztor.int</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="transf_ztor_mode.html"><code>transf_ztor_mode</code></a></td><td>transf.ztor.mode</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fmtp.html"><code>fmtp</code></a></td><td>fmtp</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fmtp2.html"><code>fmtp2</code></a></td><td>fmtp2</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fmtt.html"><code>fmtt</code></a></td><td>fmtt</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="fmtx.html"><code>fmtx</code></a></td><td>fmtx</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="replmiss.html"><code>replmiss</code></a></td><td>replmiss</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="dfround.html"><code>dfround</code></a></td><td>dfround</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="to_long.html"><code>to_long</code></a></td><td>to.long</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="to_table.html"><code>to_table</code></a></td><td>to.table</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="to_wide.html"><code>to_wide</code></a></td><td>to.wide</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="blsplit.html"><code>blsplit</code></a></td><td>blsplit</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="bldiag.html"><code>bldiag</code></a></td><td>bldiag</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="matreg.html"><code>matreg</code></a></td><td>matreg</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="getmfopt.html"><code>getmfopt</code></a></td><td>getmfopt</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="setmfopt.html"><code>setmfopt</code></a></td><td>setmfopt</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
<tr><td><a href="emmprep.html"><code>emmprep</code></a></td><td>emmprep</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="reporter.html"><code>reporter</code></a></td><td>reporter, reporter.rma.uni</td><td><span class="badge partial" title="Measured with gaps">Measured with gaps</span></td></tr>
</tbody></table>
```

## Other Methods

```{raw} html
<p>Other method functions.</p>
<table class="ref"><thead><tr><th>Name</th><th>R name</th><th>Status</th></tr></thead><tbody>
<tr><td><a href="getitem_escalc.html"><code>getitem_escalc</code></a></td><td>[.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="dollar_assign_escalc.html"><code>dollar_assign_escalc</code></a></td><td>$&lt;-.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="cbind_escalc.html"><code>cbind_escalc</code></a></td><td>cbind.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="rbind_escalc.html"><code>rbind_escalc</code></a></td><td>rbind.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
<tr><td><a href="head_escalc.html"><code>head_escalc</code></a></td><td>head.escalc</td><td><span class="badge partial" title="Recorded as matching R (details below)">Recorded as matching R (details below)</span></td></tr>
</tbody></table>
```

## Miscellaneous Documentation

```{raw} html
<p>Miscellaneous documentation on models, recommendations, and options.</p><p class="note">No exported Python name falls in this section.</p>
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
<tr><td><a href="reporter_rmd.html"><code>reporter_rmd</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="load_metadat.html"><code>load_metadat</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
<tr><td><a href="list_metadat.html"><code>list_metadat</code></a></td><td>none</td><td><span class="badge nv" title="not yet compared with R">NOT VERIFIED against R</span> <span class="small">(not yet compared with R)</span></td></tr>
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
```
