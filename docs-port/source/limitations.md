# Limitations and documented gaps

```{raw} html
<p>This page lists what <code>metafor</code> for Python does not do yet, or does differently from R, and what that means for you. <strong>NOT VERIFIED</strong> means we have not yet compared that function's output with R's, so treat its results as unchecked; it does not mean the function is wrong.</p><p>Everything here comes from the project's own recorded comparison reports. A gap listed here is a measured or stated fact in those reports, not a new finding of this site. Each entry has a plain-language lead and a collapsible <em>Details and source</em> section with the exact figures and the source. This list is not exhaustive: anything not listed is not thereby verified.</p>
```

## rma.ls (location-scale models)

```{raw} html
<p><strong>What this means for you.</strong> A location-scale model lets the heterogeneity itself depend on a moderator. For these models <code>metafor</code> for Python uses a different search routine from R&#x27;s, so results can differ noticeably (in one test a scale parameter came out as -37.2 where R gave -24.2). Check rma.ls results against R before relying on them. The other gaps recorded for this group are measure=GEN input and some options that are not implemented.</p><details><summary>Details and source</summary><ul><li>metafor for Python and <code>metafor</code> for Julia use BFGS plus Newton where R uses nlminb (nlminb&#x27;s own optimiser). ls-norm: alpha2 -37.2 vs R -24.2 (rel 0.54); confint for ls ML/REML upper bound 2.3535 vs 2.3114 (rel 1.8e-2); link=identity, optbeta, randhet, alpha.min/alpha.max and optimizer choices not implemented; confint type=GENQ needs CompQuadForm farebrother (not implemented). permutest.rma.ls p-values differ up to 14%. The user decided to keep these gaps (the project notes (univariate-model comparison record)).</li><li>Source: <code>the project notes (univariate-model comparison record); the project notes (overall summary)</code></li></ul></details>
```

## rma_mv (multilevel models)

```{raw} html
<p><strong>What this means for you.</strong> rma_mv fits models with several effect sizes per study or other nested structure. Its results agree with R only to a relative difference of about 1e-6 to 1e-4 (roughly 4 to 6 significant digits), because R&#x27;s own optimiser stops early, and some model structures (listed in the details) give different answers from R. Printing a summary of an rma_mv fit is not available yet. Whether hatvalues and ranef work for rma_mv is unclear: two of the project&#x27;s reports disagree.</p><details><summary>Details and source</summary><ul><li>R&#x27;s nlminb (not implemented) stops short; full fits agree with R only to a relative difference of about 1e-6 to 1e-4 where it does. Cases that differ: sp-SPGAU, two-UN-HCS, sp-SPLIN, ucminf. Not done: print and summary text for rma.mv, vccon, optbeta, UNR, PHY*, dist=gcd, real sparse algebra, predict for GEN/GDIAG. The multivariate-model record lists hatvalues/ranef for rma.mv as not done, while the diagnostics record lists rma.mv hatvalues in its matched influence group (reports of 689 pass / 3 fail and 692 / 0, both larger than the 446 R cases recorded for that group); the records are not reconciled, so a match with R for rma.mv hatvalues and ranef is not established.</li><li>Source: <code>the project notes (multivariate-model comparison record); the project notes (overall summary)</code></li></ul></details>
```

## selmodel (selection models)

```{raw} html
<p><strong>What this means for you.</strong> Selection models can be fitted, but three of R&#x27;s optimisers (Nelder-Mead, nlminb and stepcon) are not implemented, and confidence intervals for these models have not yet been compared with R.</p><details><summary>Details and source</summary><ul><li>Not implemented: Nelder-Mead, nlminb and stepcon (Rsolnp/nloptr) optimizers. confint.rma.uni.selmodel NOT VERIFIED.</li><li>Source: <code>the project notes (diagnostics comparison record)</code></li></ul></details>
```

## rma_glmm (binomial and Poisson models)

```{raw} html
<p><strong>What this means for you.</strong> rma_glmm results match R to within 1e-4 in only 136 of the 334 scored test cases (2 further listed cases were not run). In the other 198 the difference is larger, and in some it is very large (for example 1.6e14 for some fixed-effect estimates with the bobyqa and nlm optimisers, and a relative p-value gap of 35, meaning 3500%). Use rma_glmm with caution and compare the result with R.</p><details><summary>Details and source</summary><ul><li>198 of the 334 scored rma.glmm fit cases (336 listed, 2 not run) are above the 1e-4 tolerance and are recorded as measured gaps; 136 are within it. Examples of recorded gaps (not a ranking; the largest are 1.6e14 on bobyqa and nlm FE and a relative p-value gap of 35, meaning a 3500% relative difference from R&#x27;s value): glmerCtrl maxfun UM.FS pval gap 0.73; CM.EL QE.Wld 0.39; scaleX FALSE CM.AL vb 1.02; UM.RS se relative gap up to 0.10 (10%). Of the 336 listed cases, 334 were scored.</li><li>Source: <code>the project notes (overall summary); the project notes (rma.glmm and utilities comparison record)</code></li></ul></details>
```

## matreg (regression from a correlation matrix)

```{raw} html
<p><strong>What this means for you.</strong> You can fit a matreg model, but printing it, summarising it, and getting confidence intervals or predictions for it are not implemented yet, so those parts have not been compared with R.</p><details><summary>Details and source</summary><ul><li>print, summary, confint and predict are not implemented (NOT VERIFIED).</li><li>Source: <code>the project notes (multivariate-model comparison record)</code></li></ul></details>
```

## Plots

```{raw} html
<p><strong>What this means for you.</strong> The recorded tests compared plot data and shapes with R&#x27;s, not images; plots are re-drawn, not pixel copies of R&#x27;s, and this site has not viewed or compared any figure. The recorded notes say radial (Galbraith) plots lack axis labels and forest-plot labels can overlap. Several plot types, listed in the details, are not available yet.</p><details><summary>Details and source</summary><ul><li>Figures are re-draws, not pixel copies. Python: radial lacks x-axis, z label and arc tick labels; forest axis ticks cramped and a weight label can overlap a CI line; plot.infl panels lack titles. Not implemented or not covered: qqnorm envelope=TRUE and gosh random subsets (R RNG), funnel of trimfill/selmodel/rma.ls objects, forest of rma.mv/ls/glmm/selmodel, preddist, plot.permutest, plot.vif, plot.rma.mv/glmm, profile computation, forest(order=vector).</li><li>Source: <code>the project notes (plot comparison record)</code></li></ul></details>
```

## Diagnostics

```{raw} html
<p><strong>What this means for you.</strong> The functions listed in the details have not been compared with R, so treat their results as unchecked. The text that diagnostic functions print has not been compared either.</p><details><summary>Details and source</summary><ul><li>NOT VERIFIED: vif(sim) and vif(reestimate) on rma.mv; print methods for all diagnostic functions; weights.rma.mv; rma.ls and rma.mh IRR/IRD in influence; rma.mv with W/R/sparse/second inner|outer term in influence; profile options pred/blup/time and plots; print.robust.rma; stepcon and Nelder-Mead/nlminb selmodel optimisers.</li><li>Source: <code>the project notes (diagnostics comparison record)</code></li></ul></details>
```

## Print and summary text

```{raw} html
<p><strong>What this means for you.</strong> For most models the printed summary text matches R&#x27;s (482 of 520 recorded cases). The 38 that do not are mostly location-scale (rma.ls) text. The printed text for rma.mv, matreg, robust, selmodel and trimfill has not been compared with R.</p><details><summary>Details and source</summary><ul><li>Not covered: print and summary text for rma.mv, matreg, robust, selmodel and trimfill. 482 of 520 recorded print/summary cases match; the 38 unmatched are mostly rma.ls text.</li><li>Source: <code>the project notes (overall summary)</code></li></ul></details>
```

## Utilities

```{raw} html
<p><strong>What this means for you.</strong> Turning a report into a PDF needs pdflatex and was not verified. Some emmprep options (joint tests and contrasts) are not covered or not implemented, and conv.fivenum could not be checked here because it needs packages that were not installed.</p><details><summary>Details and source</summary><ul><li>reporter to PDF needs pdflatex (not verified); emmprep joint tests and contrasts not covered and 8 emmprep cases not implemented; conv.fivenum needs packages absent here (not verified).</li><li>Source: <code>the project notes (overall summary); the project notes (rma.glmm and utilities comparison record)</code></li></ul></details>
```

## Platform dependence

```{raw} html
<p><strong>What this means for you.</strong> R rounds slightly differently on Apple-silicon Macs. Tetrachoric correlations match R to 2e-9 on such a Mac; the reports do not say how closely they match on other computers, so do not assume 2e-9 there. With SciPy 1.16, 44 tests of the robust-variance code differ from R by about 1.4e-10 (a tiny rounding difference with no practical effect); with SciPy 1.18 all 385 pass.</p><details><summary>Details and source</summary><ul><li>R on arm64 uses fused multiply-adds; the tetrachoric and conv_2x2 code mirror them and match R on arm64 only (RTET to 2e-9). Under SciPy 1.16 the diagnostics suite robust suite shows 44 rounding failures near 1.4e-10 against a 1e-10 tolerance; SciPy 1.18 passes 385 of 385.</li><li>Source: <code>the project notes (overall summary)</code></li></ul></details>
```

## NumPy 2.5

```{raw} html
<p><strong>What this means for you.</strong> An incompatibility with NumPy 2.5.5 was found and fixed, and the tests were run again cleanly. This site was built with NumPy 2.5.5.</p><details><summary>Details and source</summary><ul><li>The project notes (overall summary)reports <code>metafor</code> for Python incompatible with NumPy 2.5.5 (one-element array to scalar conversion). The diagnostics record records that those conversions were replaced in uni_methods.py and w5_matreg.py and that the re-run was clean. This site was built with NumPy 2.5.5.</li><li>Source: <code>the project notes (overall summary); the project notes (diagnostics comparison record)</code></li></ul></details>
```

## Tolerances

```{raw} html
<p><strong>What this means for you.</strong> A tolerance is how close two numbers must be to count as a match. Where a tolerance is recorded, the default is a relative difference of 1e-10 (about ten significant digits). Several families used looser tolerances, named in the details, because R itself is less precise there. For many groups the reports record no tolerance at all (the status then reads &#x27;Recorded as matching R (details below)&#x27;), so do not assume 1e-10 for them.</p><details><summary>Details and source</summary><ul><li>Default relative tolerance, where one is recorded, is 1e-10. Looser tolerances, as the records give them: selmodel: 1e-7 for beta and tau2, 1e-6 for delta and 1e-5 for Hessian-derived quantities, with 19 per-case overrides; profile for rma.mv: rtol 1e-5; rma_mv full fits: 163 per-case override entries, almost all between 1e-6 and 1e-4 relative; rma_mv likelihood (two-UN-HCS QM): 3.7e-7 against the stated 1e-8; rma_glmm fits: 1e-4; tetrachoric correlation (RTET): 2e-9, on Apple-silicon Macs only. They are listed in the per-file provenance notes and in the tests data folder.</li><li>Source: <code>the project notes (overall summary); per-file provenance notes</code></li></ul></details>
```

## Datasets

```{raw} html
<p><strong>What this means for you.</strong> The classic example datasets (from the R package metadat) are not included, because their licences are unclear. You can load them yourself from a folder you provide; the examples show how.</p><details><summary>Details and source</summary><ul><li>No dataset is bundled. metadat declares only GPL (&gt;= 2) for the package and no data page states a licence for the underlying data; all 39 datasets are marked unresolved. The loader reads a folder you provide.</li><li>Source: <code>the project notes (overall summary)</code></li></ul></details>
```

## Not yet decided

```{raw} html
<p><strong>What this means for you.</strong> These are open questions for the developers, such as which of two versions of the influence diagnostics becomes the standard and whether to implement R&#x27;s nlminb optimiser. They do not affect the basic examples.</p><details><summary>Details and source</summary><ul><li>Which influence implementation is the default (the univariate-model suite&#x27;s or the diagnostics suite&#x27;s); the `.default` methods, the `rma` and `rma_uni` alias, base-R links and the dependency policy; whether to implement nlminb; GENQM (farebrother).</li><li>Source: <code>the project notes (overall summary)</code></li></ul></details>
```

## Release checklist

```{raw} html
<p><strong>What this means for you.</strong> The project notes (dated 2026-11-27) describe an internal release checklist of 89 checks and list none as signed off, so this is not a release. The repository also holds a separate, shorter checklist file (GATES.md) whose listed gates are ticked; this site has not reconciled the two lists. Nothing on this site is a checklist pass.</p><details><summary>Details and source</summary><ul><li>0 of 89 gates are marked met; about 80 gate scripts are unwritten. Nothing on this site is a gate pass.</li><li>Source: <code>the project notes (overall summary)</code></li></ul></details>
```

## R functions with no exported Python name

```{raw} html
<p><strong>What this means for you.</strong> If an R function you use is in this list, you cannot call it from <code>metafor</code> for Python under its R name; it may exist under a different name or not at all (this list shows exported names only).</p><details><summary>Details and source</summary><p>From the API contract (the project's list of R functions and their Python names), these R functions have no matching exported name in <code>metafor</code> at build time (7 of the contract's function rows).</p><p><code>cmicalc</code>, <code>contrmat</code>, <code>deltamethod</code>, <code>metafor.news</code>, <code>pairmat</code>, <code>se</code>, <code>vec2mat</code></p></details>
```
