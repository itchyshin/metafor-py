# PROVENANCE: plots group B (addpoly, plot.rma.*, plot.infl, gosh / plot.gosh, cumul / plot.cumul / forest.cumul, plot.profile), Python

Source: R metafor 5.3-4 (pinned commit 0031b3e): addpoly.default.r / addpoly.rma.r / addpoly.predict.rma.r,
forest.rma.r, forest.cumul.rma.r, funnel.rma.r, plot.rma.uni.r / plot.rma.mh.r / plot.rma.peto.r,
plot.infl.rma.uni.r, gosh.rma.r, plot.gosh.rma.r, misc.func.hidden.profile.r, cumul.rma.{uni,mh,peto}.r,
plot.cumul.rma.r, plot.profile.rma.r; R 4.6.0 graphics/stats sources for hist(), density(), colorRamp(), rgb(),
abbreviate().  Test: `tests/port/test_plots_addpoly_gosh.py` against `planning/w3/oracle-w3-b.json` (40 cases, not 45).
Rule: TRACE-SPEC (call order, compared arguments, usr, hist()/density() results, return values), rtol 1e-10
(REML-based cases 1e-8).  Port traces are dumped to the scratchpad `w3-out/py-<case>.json`.

## Result: 39 of 39 comparable cases pass (+1 input-only case), 0 skipped expression labels

| group | cases | max relative gap |
|---|---|---|
| addpoly (rma, predict, default, ci, shade, transf) | 6/6 | 2.5e-11 (shade colour ramp) |
| plot.rma.uni (DL, mods, FE, noqq), plot.rma.mh, plot.rma.peto | 6/6 | 7.8e-13; mods REML 4.7e-10 (tol 1e-8) |
| plot.infl (DL, mods, dfbs, both, which, slab3) | 6/6 | 3.4e-12 |
| gosh (DL, FE: res columns + incl matrix, 511 subsets) | 2/2 | 1.7e-13 |
| plot.gosh (I2, tau2, QE, H2, FE; incl. hist/density results, final value 1) | 5/5 | 1.7e-11 |
| cumul (DL, REML.year, mh, peto; ret only) | 4/4 | 8.7e-14 |
| plot.cumul (DL, REML, mh, peto; incl. returned estim/yval/col) | 4/4 | 1.5e-14 |
| forest.cumul (DL, REML, mh, peto; incl. returned list) | 4/4 | 2.7e-14 |
| plot.profile (plot, nocline) | 2/2 (plot half only) | 6.4e-15 |
| profile.obj | not testable: it is R's profile() result and the input of the two plot.profile cases | |

Also: `test_gosh_refit_path` (every subset refitted with the port's own rma_uni, fast=False): k, QE, I2, tau2, tau,
estimate agree with R to 1.8e-13 for FE and DL; H2 differs for 36 of the 511 DL subsets (see below).
Re-runs at the end: test_plots_radial_labbe 47 pass, 2 fail (llplot.OR, llplot.OR.scale: the BiasedUrn noise 3.3e-10 / 1.9e-10
already listed in PROVENANCE-plots-radial-labbe, unchanged); test_s4_oracle 14/14.

## What the cases do NOT verify (gaps)

- plot.profile: only the plot is verified by the cases of this file. profile() itself has been ported since (it runs for
  rma.uni and rma.mv fits, with several components); the tests here still build the profile object from the oracle
  `profile.obj`. The expression labels xlab/main of that object were dropped by the oracle (conv() of an expression),
  so the port uses R's deparsed default text.
- plot.gosh: only the intercept-only branch (histograms + densities + scatter) has an oracle case here. The pairs()
  display for models with moderators and `trim=` run now, but have no oracle case in this file. gosh() enumerates all
  subsets up to 10^6; random subsets (more than 10^6 subsets, or `subsets=`, with `seed=`) run as well and have no
  oracle case in this file. gosh() of rma.mh / rma.peto (refit with the port's rma_mh/rma_peto) has no oracle case.
- gosh refit vs R closed form: R's fast path for DL gives H2 = Q/(k-1); rma_uni(DL) gives H2 from tau2 (1/(1-I2/100)).
  They differ for 36 of the 511 DL subsets (max abs difference 1.0). The port's default
  (`fast=True`) follows R's fast path and matches the oracle; this is an inconsistency inside R, not a port error.
- forest_rma (traced, new): predstyle 'shade'/'dist', `preddist` and rma.mv / rma.glmm / selmodel fits now run, with no
  oracle case in this file (forest of an rma.ls fit is refused with R's wording; addpoly has 'shade'). Options exercised by the oracle only: addfit=FALSE, slab, ylim, rows, atransf, the
  default int-only and moderator displays inside plot.rma. Untested by an oracle case: showweights, order=, shade=,
  ilab with ilab.lab, header expressions, olim, per-point col/pch/psize, xlab vectors, predstyle line2/polygon/
  diamond/bar (ported from the R code), constarea=TRUE.
- cex.adj: R decides `cex.adj` from strheight("O"); the port approximates the font height (0.72 em on the 7 inch
  device). The threshold (k * strheight > 0.8 * height) is not reached by any of the 13-study oracle cases, so the
  approximation is untested; with `par("cex")` = 0.83 in the 2 x 2 layout of plot.rma the forest `cex`, polygon
  heights and CI-end heights match R.
- funnel_rma (traced, new): the default path of rma.uni / rma.mh / rma.peto only (no trimfill, selmodel, rma.mv,
  legend, several levels). yaxis 'sei' is verified; 'vi', 'seinv', 'vinv', 'ni', 'ninv', 'sqrtni', 'sqrtninv',
  'lni', 'wi' follow the R code but have no oracle case.
- addpoly: predstyle 'dist' and `preddist` run now (no oracle case in this file). 'line' and 'shade' are verified;
  'line2', 'polygon', 'diamond', 'bar' follow the R code without an oracle case. 'shade' with `transf` is not ported.
- cumul (private, cumul_plot): collapse=TRUE, transf and knha/t tests follow R but have no oracle case. rma.mh /
  rma.peto fits need `x.outdat_f` attached (as in round 1); the `digits` field is the nine-element default (4 each)
  because the port's fits do not store `digits`.
- plot.infl: only the na.omit path (R's default) has an oracle case; the port follows the na.action in force and has a
  `col_na` argument for the na.exclude / na.pass lines, with no oracle case in this file.
- Rendering (matplotlib) is a faithful redraw of the trace, not a pixel copy: multi-panel layouts (mfrow, layout())
  are reproduced, but fonts, mathtext labels, `las`, `cex` of text and the exact margins are approximate. Only the
  trace and return values are compared with R.

## Shared infrastructure edited (all w3_* files, owned by this group)

- plot_trace: log-axis usr (`plot(log="y")`), `Trace.hist()` / `Trace.density()` (record the call and R's result),
  `fmtx(drop0ifint=)` now drops trailing zeros only when `digits` is an integer (R: 2L), not a double (3).
- r_graphics_funs (new): R's hist() (pretty + Sturges, C_BinCount), density() (bw.nrd0, linear binning, FFT, 512 points,
  R 4.6 `old.coords=FALSE`), colorRamp / colorRampPalette / rgb() / col2rgb(), abbreviate().
- radial_plot, qqnorm_plot: optional `_trace=` so plot_rma records all four panels in one trace.
- plot_render: multi-panel figures (`trace.groups`, layout() records), log y axis, vector rect/segments colours,
  plots with data, mathtext for `paste()` expressions.
- tests/port/plot_compare.py: `compare_trace(..., check_ret=True)` also compares the recorded results of hist()/density()/
  qqnorm() calls.
