# R help-page examples in Python and Julia (metafor 5.3-4)

Date: 2026-11-28 (re-run with the bundled datasets and the current src/); Julia scripts adapted to the DataFrame `load_dataset()` and re-run 2026-11-29. Every R help page (`man/*.Rd`) of the pinned metafor 5.3-4 source that has an Examples section
(94 pages) now has two native scripts:

- Python: `examples/rd/<topic>.py` (this worktree)
- Julia: `examples/rd/<topic>.jl` (`/Users/z3437171/metafor-work/Metafor.jl-m2`)

Each script does the same steps as the R example, in the same order, with native names. It keeps every R comment
in the same place (checked by `examples/rd/_harness/check_comments.py`: 0 missing in all 188 files), and it adds a
short `# Python:` / `# Julia:` note where a line works differently. `\dontrun{}` code is not translated.
Nothing is committed.

## How the check works

- **R reference:** metafor **5.3.4** (from `/Users/z3437171/metafor-work/Rlib-5.3-4`) with metadat 1.6.0.
  `_harness/r_record.R` runs each example, one top-level expression at a time, and records only the numbers of
  every visible value. These include rma fields, numeric list elements and computed data-frame columns.
  A column whose values all occur in a column of a metadat dataset is not recorded (`SKIPPED_RAW`), so no dataset
  rows are stored. Output is in `examples/rd/_r_outputs/` (git-ignored through `.git/info/exclude`, as is `examples/rd/_out/`).
- **Port side:** `rec("L<n>", obj)` (Python) and `@rec "L<n>" obj` (Julia) take from the native object the
  same components that R recorded for line n, by R name ('.' becomes '_'). They store nothing that R did not record.
  `step()` / `@step` record a failing port step and let the script go on.
- **Data:** the scripts load the metadat datasets now bundled with the ports: Python
  `metafor.w6_data.load_dataset("dat.bcg")` (a pandas DataFrame) and Julia `Metafor.load_dataset("dat.bcg")`
  (a DataFrame since 2026-11-29: factors are strings, levels are in column metadata; the scripts add `yi`/`vi` with `dat = copy(dat_bcg); dat.yi = es.yi`, no longer `merge()`). Neither is exported at top level yet. Only the three matreg pages also read
  `mtcars.csv` (R datasets, not part of metadat) from `$METADAT_CSV_DIR`. No data rows are in the scripts.
- **mtcars left as is (checked 2026-11-29):** the three matreg pages still read `mtcars.csv` from `$METADAT_CSV_DIR`. No metadat dataset can stand in (the R example's numbers depend on mtcars), and typing mtcars inline would redistribute a table whose licence is not clear to us (R datasets, from Motor Trend 1974). The CSV is made locally with `write.csv(mtcars, "mtcars.csv", row.names = FALSE)` and is never shipped.
- **Tolerance:** "ex" means |a-b| <= 1e-8 * max(|a|,|b|) + 1e-14. "pr" means agreement at R's printed precision
  (5e-5 relative). Anything else is "diff" (or "len" when the lengths differ). "miss" means the port object has no
  such component, "abs" means the port script recorded no value for that R line, and "err" means a port step raised.
- **Re-run:** `METADAT_CSV_DIR=<folder> examples/rd/_harness/run_all.sh`. It runs one Python process and one
  Julia process (all scripts in a single session each), then `compare.py`. Results go to `examples/rd/_out/compare.tsv`
  and `compare-detail.tsv`.

## Summary

R recorded **4,712 numbers** across 94 pages.

| | ex | pr | diff + len | miss | abs | err (steps) |
|---|---|---|---|---|---|---|
| Python | 4,323 | 230 | 19 | 64 | 76 | 20 |
| Julia | 4,066 | 231 | 18 | 305 | 92 | 21 |

So 96.6% of R's numbers are reproduced in Python and 91.2% in Julia, at 1e-8 or at R's printed precision.
Only 19 (Python) and 18 (Julia) recorded numbers truly disagree. The rest are gaps: a missing component or a
failing step.

Topic counts (per language):

| status | Python | Julia |
|---|---|---|
| runs and matches (all recorded numbers ex or pr) | 57 | 56 |
| runs with differences | 6 | 6 |
| partial (all numbers that exist match, but some steps fail or components are missing) | 9 | 10 |
| runs, nothing to compare (graphics only, or R printed no numbers) | 22 | 22 |
| of these, with failing graphics steps | 1 | 3 |
| not translatable (whole example in `\dontrun`) | 1 (metafor.news) | 1 |

All 188 scripts run to the end: no script crashes, because every known failing step is guarded.

Caveats:

1. **Python plots are not drawn.** matplotlib is not installed in the shared venv
   (`/Users/z3437171/Dropbox/Github Local/metafor-py/.venv`). The Python plot calls use `draw=False` and check
   only the plot data; drawing is untested. Julia has no CairoMakie, so plot calls return traces and print a warning.
2. **Unintegrated Julia files.** 37 files in Julia `src/port/` are not included by `src/Metafor.jl`. Many
   scripts load the ones they need with `rd_load("<file>.jl")`, which runs `Base.include(Metafor, file)` as the files'
   own headers instruct. Those topics work only with that extra step.
3. **Optimizer differences.** "pr" differences come from iterative fits (location-scale models, rma.mv, rma.glmm,
   profile). They are about 1e-7 relative and the same in both ports.
4. **mfopt depends on session state.** Its results depend on what earlier scripts in the same session set.

## Per-topic table

Counts per cell are from `compare.py`. "R values" = numbers R recorded; "R errors" = steps that fail in R itself
(missing optional packages clubSandwich, calculus, estmeansd, metaBLUE, BiasedUrn). Those steps are skipped with a
comment.

| topic | R values | Python | Julia | notes |
|---|---|---|---|---|
| addpoly.default | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | draw=False / trace objects; no numbers recorded in R |
| addpoly.predict.rma | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | same |
| addpoly.rma | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | same |
| aggregate.escalc | 24 | runs and matches `ex=24 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=24 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| anova.rma | 269 (R errors 4) | runs and matches (some at print precision) `ex=266 pr=3 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=266 pr=3 diff=0 len=0 miss=0 abs=0` | pr = print-level only (L84 pval, sigma2, QMp); clubSandwich/robust steps skipped (ERROR in R). Julia needs rd_load for rma.mv anova and anova_list |
| baujat | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | draw=False |
| bldiag | 12 | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| blsplit | 8 | runs and matches `ex=8 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=8 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| blup | 5 | runs and matches `ex=5 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=5 pr=0 diff=0 len=0 miss=0 abs=0` | plot call removed (graphics-only part) |
| cmicalc | 1 | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| coef.permutest.rma.uni | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | nothing recorded by R |
| coef.rma | 7 | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| confint.rma | 4 | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| contrmat | 7 | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0` | Julia needs rd_load for tr_contrast_pair_vector_matrix_helpers.jl |
| conv.2x2 | 89 | runs and matches `ex=89 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=89 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| conv.delta | 358 | runs and matches `ex=358 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=358 pr=0 diff=0 len=0 miss=0 abs=0` | Python needed column overrides at L106, L154, L162 (see findings) |
| conv.fivenum | 83 (R errors 4) | runs and matches `ex=83 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=83 pr=0 diff=0 len=0 miss=0 abs=0` | attributes tval/crit recorded rounded to 3 digits as R printed them |
| conv.wald | 71 | runs and matches `ex=71 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs and matches `ex=71 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| cumul | 144 | runs with differences `ex=141 pr=0 diff=3 len=0 miss=0 abs=0` | runs with differences `ex=123 pr=0 diff=6 len=0 miss=0 abs=15 err=1` | diff = `slab.null` only (L16, L17, L50 in Python; L16, L17, L27, L28, L38, L39 in Julia): rma() does not pick up the slab stored by escalc(). Julia L50 (NA in yi + subset) fails with BoundsError. |
| deltamethod | 60 (R errors 4) | runs with differences `ex=27 pr=30 diff=3 len=0 miss=0 abs=0` | runs with differences `ex=27 pr=30 diff=2 len=0 miss=1 abs=0` | After the two rma_mv fixes, Python and Julia agree with each other; 2 diffs left in each, UN-fit rho and pval at 1e-6 to 5e-5 relative (optimizer). Python L35 digits is NaN (current src, not from these fixes). The four deltamethod() lines fail in R itself. |
| dfround | 12 | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` | coefficient table built from the fit (no coef(summary()) accessor). |
| emmprep | 182 | partial `ex=171 pr=11 diff=0 len=0 miss=0 abs=0 err=4` | runs and matches (some at print precision) `ex=171 pr=11 diff=0 len=0 miss=0 abs=0` | all recorded numbers match (Julia err 1 to 0 in the 2026-11-29 run). Python: emmeans(weights=, by=) unsupported, emmprep(rma.mv) rejected. Julia: only `emmprep_args()` exists; `emmprep(::RmaUni)` has no method. |
| escalc | 21 | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| fitstats | 12 | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| fitted.rma | 1 | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| forest.cumul.rma | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | Both run without errors with the current src (the exported forest() used to reject the cumul() result). |
| forest.default | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | Python via unexported `forest_default`. Julia `forest_default_trace` fails when `ci_lb`/`ci_ub` or `xlim`/`alim` are given. |
| forest.rma | 10 | partial `ex=10 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | partial `ex=9 pr=0 diff=0 len=0 miss=0 abs=1 err=8` | Python: 1 step fails (was 6), recorded layout values match. Julia: predstyle shade/dist, preddist, rma.mv forest, vector shade not ported (8 steps). |
| formatters | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | R recorded nothing (character output). |
| formula.rma | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | R recorded nothing. Julia formula in yi works with the current src. |
| fsn | 125 | runs and matches `ex=125 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=125 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| funnel | 0 | runs (graphics/no numbers in R), 1 step(s) fail `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | runs (graphics/no numbers in R), 1 step(s) fail `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | Python: 1 step fails (was 5). Julia: S4 funnel() lacks level/shade/legend/pch/back (1 step). |
| gosh | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | gosh() and its plot are in \dontrun{}; only the rma() fit is left, and R recorded nothing. |
| hc | 43 | runs and matches `ex=43 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=43 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| hettest | 21 | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | hettest() itself is in \dontrun{}. |
| influence.rma.mv | 24 | runs and matches (some at print precision) `ex=15 pr=9 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=15 pr=9 diff=0 len=0 miss=0 abs=0` | Julia needs `rd_load("tr_other_rma_mv_extractor_diagnostic_methods.jl")`. |
| influence.rma.uni | 21 | runs and matches (some at print precision) `ex=20 pr=1 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=20 pr=1 diff=0 len=0 miss=0 abs=0` | Both match; Python plot_infl(influence(res)) now works (current src). |
| labbe | 21 | partial `ex=21 pr=0 diff=0 len=0 miss=0 abs=0 err=3` | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | Python labbe() fails on a fit made with `n1i/n2i`; works for a fit made with `bi/di`. |
| leave1out | 80 | runs and matches `ex=80 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=80 pr=0 diff=0 len=0 miss=0 abs=0` | Julia `cluster=` needs `Metafor.W4Influence.leave1out`. |
| llplot | 0 (R errors 1) | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | R's second call fails in R itself (BiasedUrn missing). |
| matreg | 242 | runs with differences `ex=162 pr=40 diff=5 len=5 miss=0 abs=30 err=2` | runs with differences `ex=162 pr=40 diff=2 len=5 miss=3 abs=30 err=1` | F has 1 value, R has 3 (F, df1, df2). After the rma_mv fixes: 2 optimizer-level diffs (L80 rho, pval) in each port. Python digits NaN at L91/L94/L127 (current src). L133 control=list(nearpd=TRUE) and L137 fail in both. R's lm() lines have no port equivalent (abs). |
| metafor.news | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | only example is inside \dontrun; stub files with a comment |
| methods.anova.rma | 46 | runs and matches `ex=46 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=46 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| methods.confint.rma | 4 | runs with differences `ex=3 pr=0 diff=1 len=0 miss=0 abs=0 nokey=1` | runs and matches (some at print precision) `ex=3 pr=1 diff=0 len=0 miss=0 abs=0 nokey=1` | Python `confint_rma_mv` gives NA for 2 upper CI bounds (R: 0.11144, 0.33383); Julia needs a `refit` closure |
| methods.escalc | 4 | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` | R evaluates `alloc == "random"` inside the object; ports take a boolean mask / function of the object |
| methods.list.rma | 9 | runs and matches `ex=9 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=9 pr=0 diff=0 len=0 miss=0 abs=0` | `subset_list_rma` used (not exported / file not included) |
| methods.matreg | 46 | runs with differences `ex=30 pr=0 diff=0 len=1 miss=0 abs=15` | runs with differences `ex=30 pr=0 diff=0 len=1 miss=0 abs=15` | L11-L19 are lm() lines: no lm in the ports (abs). `F` is a scalar in the ports, R records c(F, df1, df2). mtcars typed in (not in metadat CSV dir) |
| methods.vif.rma | 29 | runs and matches `ex=29 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=29 pr=0 diff=0 len=0 miss=0 abs=0` | `vif` result is a list of dicts, not R's named list; script rebuilds R's layout |
| mfopt | 10 | runs with differences `ex=2 pr=0 diff=1 len=0 miss=7 abs=0` | runs with differences `ex=2 pr=0 diff=1 len=0 miss=7 abs=0` | no default options check/silent; on a fresh session `getmfopt("space")` gives None/nothing (R: TRUE) |
| model.matrix.rma | 1 | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| pairmat | 231 | runs and matches `ex=231 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=231 pr=0 diff=0 len=0 miss=0 abs=0` | pairmat(btt=..) without model (R uses last model) not available: model passed explicitly |
| permutest | 66 | runs and matches `ex=66 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=66 pr=0 diff=0 len=0 miss=0 abs=0` | `permutest(res, exact="i")` works in both |
| plot.cumul.rma | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | both need the W3 cumul (see findings) |
| plot.gosh.rma | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | only the `rma(method="EE")` fit runs, gosh/plot are \dontrun |
| plot.infl.rma.uni | 0 | runs (nothing recorded) `no-output` | runs (graphics/no numbers in R), 1 step(s) fail `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | Julia `plot_infl(slab_style=3)` not ported |
| plot.permutest.rma.uni | 21 | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | only the model fit runs, rest is \dontrun |
| plot.rma | 0 | runs (nothing recorded) `no-output` | runs (graphics/no numbers in R), 2 step(s) fail `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 err=2` | Python: qqplot with the default envelope now runs (current src). Julia: still NotImplementedInPort. |
| plot.rma.uni.selmodel | 21 | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | partial `ex=21 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | Julia `plot_selmodel(sel2; add=true, col="blue")` MethodError |
| plot.vif.rma | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` | only the `rma` fit runs, vif(sim)/plot are \dontrun |
| predict.matreg | 7 | partial `ex=6 pr=0 diff=0 len=0 miss=0 abs=1` | partial `ex=6 pr=0 diff=0 len=0 miss=0 abs=1` |  |
| predict.rma | 173 | partial `ex=143 pr=0 diff=0 len=0 miss=0 abs=30 err=3` | partial `ex=143 pr=0 diff=0 len=0 miss=0 abs=30 err=3` | the 3 named-`newmods` calls (L73-L75) fail in both |
| print.escalc | 12 | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=12 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| profile.rma | 25 | runs and matches (some at print precision) `ex=19 pr=6 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=19 pr=6 diff=0 len=0 miss=0 abs=0` | rma.mv bivariate fit: se, zval, pval, vb, tau2, QMp differ at ~1e-7 relative; profile() calls run |
| qqnorm.rma | 0 | runs (nothing recorded) `no-output` | runs (graphics/no numbers in R), 2 step(s) fail `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 err=2` | Python: default envelope=TRUE now runs (current src). Julia: envelope=TRUE still NotImplementedInPort. |
| radial | 3 | runs and matches `ex=3 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=3 pr=0 diff=0 len=0 miss=0 abs=0` | plots run; abline() has no counterpart |
| ranef | 5 | runs and matches `ex=5 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=5 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| ranktest | 4 | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| rcalc | 7 | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0 nokey=7` | runs and matches `ex=7 pr=0 diff=0 len=0 miss=0 abs=0 nokey=7` |  |
| regplot | 174 | partial `ex=174 pr=0 diff=0 len=0 miss=0 abs=0 err=4` | partial `ex=174 pr=0 diff=0 len=0 miss=0 abs=0 err=1` | Py: `pred=<predict object>` not ported (3 steps) and `poly(anum, degree=2, raw=TRUE)` fails (positional `poly(anum, 2, raw=TRUE)` works). Jl: only the `degree=2` form fails. Plot calls run (Py with draw=False, Jl without CairoMakie). |
| regtest | 360 | partial `ex=311 pr=0 diff=0 len=0 miss=49 abs=0` | partial `ex=99 pr=0 diff=0 len=0 miss=261 abs=0` | Py: values match; the missing 49 are lm-style `fit` components (coefficients, residuals, ...). Jl: no `fit` component at all (see findings). |
| replmiss | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=2` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=2` |  |
| reporter | 0 | runs (nothing recorded) `no-output` | runs (nothing recorded) `no-output` |  |
| residuals.rma | 6 | runs and matches `ex=6 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=6 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| rma.glmm | 21 | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=21 pr=0 diff=0 len=0 miss=0 abs=0` | only the rma.uni() call is outside \dontrun |
| rma.mh | 34 | runs and matches `ex=34 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=34 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| rma.mv | 73 | runs and matches (some at print precision) `ex=56 pr=17 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=56 pr=17 diff=0 len=0 miss=0 abs=0` | pr-level differences only (REML optimizer) |
| rma.peto | 17 | runs and matches `ex=17 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=17 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| rma.uni | 463 | runs and matches (some at print precision) `ex=417 pr=46 diff=0 len=0 miss=0 abs=0` | runs and matches (some at print precision) `ex=417 pr=46 diff=0 len=0 miss=0 abs=0` | pr = location-scale fits (optimizer). Julia formula in yi (L32) works with the current src (it failed before). |
| robust | 170 (R errors 4) | runs and matches (some at print precision) `ex=143 pr=27 diff=0 len=0 miss=0 abs=0` | runs with differences `ex=119 pr=27 diff=0 len=1 miss=23 abs=0` | clubSandwich steps skipped (error in R). Jl: robust(RmaUni) returns only the changed components, so beta, tau2, k, ... are missing. |
| se | 24 | runs and matches `ex=24 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=24 pr=0 diff=0 len=0 miss=0 abs=0` | needs `rd_load` in Jl |
| selmodel | 156 | runs and matches `ex=156 pr=0 diff=0 len=0 miss=0 abs=0 nokey=3` | runs and matches `ex=156 pr=0 diff=0 len=0 miss=0 abs=0 nokey=3` | all selmodel() calls are \dontrun in R |
| simulate.rma | 28 | runs and matches `ex=28 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=28 pr=0 diff=0 len=0 miss=0 abs=0` | seed=1234 reproduces R's draws exactly in both |
| tes | 20 | runs and matches `ex=20 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=20 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| to.long | 9 | runs and matches `ex=9 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` | runs and matches `ex=9 pr=0 diff=0 len=0 miss=0 abs=0 nokey=1` |  |
| to.table | 3 | runs and matches `ex=3 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=3 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| to.wide | 0 | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=4` | runs (graphics/no numbers in R) `ex=0 pr=0 diff=0 len=0 miss=0 abs=0 nokey=4` |  |
| transf | 28 | runs and matches `ex=28 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=28 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| trimfill | 86 | partial `ex=86 pr=0 diff=0 len=0 miss=0 abs=0 err=2` | runs and matches `ex=86 pr=0 diff=0 len=0 miss=0 abs=0` | Py: `funnel(taf, cex=1.2)` TypeError. Jl: both funnel steps run in the 2026-11-29 run (were failing before; not from the DataFrame change). |
| update.rma | 125 | runs and matches (some at print precision) `ex=104 pr=21 diff=0 len=0 miss=0 abs=0` | partial `ex=102 pr=21 diff=0 len=0 miss=2 abs=0` | pr = rma.glmm fits (optimizer). Jl: `ddf` missing on RmaGlmm. |
| vcalc | 37 | runs and matches `ex=37 pr=0 diff=0 len=0 miss=0 abs=0 nokey=5` | runs and matches `ex=37 pr=0 diff=0 len=0 miss=0 abs=0 nokey=5` |  |
| vcov.rma | 4 | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=4 pr=0 diff=0 len=0 miss=0 abs=0` |  |
| vec2mat | 1 | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0 nokey=3` | runs and matches `ex=1 pr=0 diff=0 len=0 miss=0 abs=0 nokey=3` |  |
| vif | 190 | partial `ex=163 pr=19 diff=0 len=0 miss=8 abs=0` | partial `ex=163 pr=19 diff=0 len=0 miss=8 abs=0` | pr = location-scale fit (L54). miss = `table` lacks zval/pval/ci.lb/ci.ub. `sim=TRUE` is \dontrun. |
| weights.rma | 2 | runs and matches `ex=2 pr=0 diff=0 len=0 miss=0 abs=0` | runs and matches `ex=2 pr=0 diff=0 len=0 miss=0 abs=0` |  |

## Missing functions and bugs found (deduplicated; not fixed, for the lanes that own the code)

### Both ports
- `rma(yi, vi, data=<escalc with slab>)` does not take the slab stored by `escalc(slab=...)`: `slab.null` is true,
  R has false (cumul L16, L17).
- `qqnorm(res)` and `plot_rma(res, qqplot=True)`: the default `envelope=TRUE` raises NotImplementedInPort
  (qqnorm.rma, plot.rma). The same calls with the envelope off run. With the current src this works in Python;
  Julia still raises.
- `predict(res, newmods=<named vector with abbreviated names>)` fails. Python has no partial name matching
  ("does not specify values for these variables: ablat, factor(alloc)random, ..."), and Julia rejects a NamedTuple
  (predict.rma L73-L75).
- `forest()`: predstyle "shade"/"dist", `preddist` and `forest()` for rma.mv are not ported (forest.rma L41, L42,
  L48, L136, L141). The exported `forest()` and `forest_cumul` reject the exported `cumul()` result; only the W3 cumul
  object works (forest.cumul.rma, plot.cumul.rma). With the current src the forest.cumul.rma calls run in both ports.
- `matreg()`: `F` holds 1 value, R's is c(F, df1, df2) (matreg L24, L29, L34, L49; methods.matreg).
  `rma_mv(cvvc="varcov")` gives no usable `vvc` for `matreg(V=res$vvc)` (matreg L137): the Hessian fails, and there
  is no `control=list(nearpd=TRUE)` ("NotImplementedInPort").
- `getmfopt()` has no defaults (check, silent, space). On a fresh session `getmfopt("space")` is None/nothing,
  while R gives TRUE (mfopt).
- `vif(res, table=TRUE)`: the table has only estimate and se, while R also has zval, pval, ci.lb and ci.ub
  (vif, 8 values). `vif()` returns a list of dicts rather than R's named list.
- Formula `poly(x, degree=2, raw=TRUE)` fails; the positional `poly(x, 2, raw=TRUE)` works (regplot).
- `escalc()` yi carries no `ni` attribute, so `regtest(..., predictor="ni")` needs an explicit `ni=` (regtest).
- No `lm()` in either port; the R lines that fit `lm()` (matreg, methods.matreg, predict.matreg) are not translated.
- `emmeans()`: Python's `EmmGrid.emmeans()` has no `weights=`/`by=`, and Julia has no `emmeans` at all (emmprep).
- `funnel()` on a `trimfill()` result fails (Python: `cex=` TypeError; Julia: `funnel(::Dict)` has no method).

### Python only
- NEW (with the bundled data; root cause found 2026-11-29, fix NOT applied because `src/metafor/reshape.py` is not owned by the examples lane): `rcalc()`, `to_long()`, `to_table()` and `to_wide()` reject a pandas DataFrame as
  `data` (`TypeError: float() argument must be ... not 'dict'`, reshape.py lines 1002, 1259, 1436, 2157), so
  `load_dataset()` output cannot go straight in.
  Cause: `_as_frame()` (reshape.py line ~361) calls `data.to_dict()`, which on a DataFrame gives `{col: {row: value}}`, so
  `_as_col` meets a dict. Fix (verified in-process by monkeypatching, then `to_long`, `to_table`, `rcalc`, `to_wide` all
  run on `load_dataset()` output and `to_long` gives the same columns as the dict route): in `_as_frame`, before the
  `to_dict` branch, add `if hasattr(data, "columns") and hasattr(data, "to_dict") and not isinstance(data, dict): data = {c: data[c].to_numpy() for c in data.columns}`.
  Once applied, the `_cols` helper can be dropped from the 11 scripts. The scripts pass `{c: df[c].to_numpy() for c in df}` instead
  (helper `_cols`, 11 scripts). `escalc()`, `rma()`, `rma_mv()` and the rest accept the DataFrame.
- **Not exported at top level** (scripts import from submodules): `pairmat`, `contrmat`, `vec2mat`
  (tr_contrast_pair_vector_matrix_helpers); `deltamethod`, `se` (tr_deltamethod_and_se_generics); `as_data_frame`,
  `subset_list_rma` (tr_list_rma_vcovmat); `as_data_frame_vif` (w4_bias); `confint_rma_mv` (tr_confint_rma_mv);
  `formula_rma`, `model_matrix_rma`, `fit_call` (tr_rma_model_object_utilities); `forest_default`, `forest_cumul`
  (w3_forest); `funnel_default` (w3_funnel); `w3_cumul.cumul`; `confint_matreg`, `summary_matreg` (tr_matreg_methods).
  `simulate_rma`/`update_rma` are in `__init__.py` now, but a session started earlier did not see them.
- **Name clashes:**
  - `metafor.model_matrix` is the formula helper, not `model.matrix.rma`.
  - `metafor.confint(<rma.mv>)` errors; use `confint_rma_mv`.
  - `metafor.coef(<rma.mv>)` and `vcov(<rma.mv>)` raise "must be an object of class rma".
  - The exported `influence` (W4) result failed in `plot_infl` with KeyError 'type'; with the current src it works.
  - The exported `cumul` (W4) result fails in `plot_cumul`.
- `confint_rma_mv` on the Berkey 1998 UN model returns NA for two upper bounds
  (R: 0.11144201794677035, 0.33382932457585318) (methods.confint.rma L41).
- FIXED (2026-11-28, uncommitted): `rma_mv(random = ~ inner | outer)` sorted the levels of a factor alphabetically,
  so with `Factor(..., levels=[...])` the tau2/rho of struct="UN" came out in the wrong order while beta was right.
  It now keeps a factor's level order, as R's `factor(<factor>)` does; plain strings stay sorted
  (`_factor(values, levels)` and `_var_levels` in `src/metafor/rma_mv.py`; test
  `tests/port/test_rma_mv_factor_levels.py`). deltamethod and matreg now give the same numbers as Julia.
- Seen with the current `src/` (other lanes' uncommitted edits, not these fixes): `matreg` results have
  `digits` = NaN (deltamethod L35, matreg L91, L94, L127), and `control=dict(nearpd=True)` now raises
  NotImplementedInPort instead of warning (matreg L133).
- `rma(..., subset=-2)`: TypeError. A numeric `subset` in `rma()` is 0-based, unlike R and unlike
  `escalc(subset=)` (cumul).
- `escalc(data=<to_long() result>)` collapses the Factor columns to length 1. `Escalc` `.yi`/`.ni` return wrong
  values for some `conv_delta` results (conv.delta L106, L154, L162).
- `forest(res, order=<character vector>)`: "could not convert string to float".
- `labbe(res)` fails for a fit made with `ai, n1i, ci, n2i` (works with `bi, di`).
- `funnel(res, yaxis="ni"/...)`: "No sample size information" for `rma(measure="ZCOR", ri=, ni=)`.
- `regplot(pred=<predict object>)`: NotImplementedInPort (L59, L62, L130).
- `regtest()` exposes `fit` only with `ret_fit=True`, and model="lm" has no lm components (49 missing values).
- `emmprep(res)` fails when the fit used an Escalc as `data` ('Escalc' object has no attribute 'items').
  `emmprep(<rma.mv>)` is rejected.
- `ranktest("yi", "vi", data=dat)` (column names + data) is rejected.
- `w4_rrng` has runif/sample only, no rnorm/rchisq. R's simulated funnel data cannot be reproduced
  (`simulate_rma(seed=)` does match R exactly).
- `matreg(y=2, x=1)`: TypeError ('int' object is not iterable).

### Julia only
- NEW (2026-11-29, `load_dataset()` now returns a DataFrame): the 94 Julia scripts were updated (about 52 used
  `merge(dat, (yi=.., vi=..))`, which has no method for a DataFrame). All 94 run again in one session; recorded numbers
  are identical to the run before the change. `to_long`, `to_table`, `to_wide` and `rcalc` (`_as_frame` in
  `src/port/reshape.jl` line ~403) still have no method for a DataFrame, only for NamedTuple, Dict, RList, RFrame and
  Matrix, so those scripts pass a NamedTuple of columns (helper `_nt(df)`). Adding
  `_as_frame(d::DataFrames.AbstractDataFrame) = _as_frame((; (Symbol(n) => d[!, n] for n in names(d))...))` would remove the helper.
  `@rec` now records a DataFrame column by column (`examples/rd/_harness/rdrec.jl`).
- **37 `src/port/*.jl` files are not included by `src/Metafor.jl`.** Examples needed:
  `tr_contrast_pair_vector_matrix_helpers.jl` (pairmat, contrmat, vec2mat), `tr_deltamethod_and_se_generics.jl`
  (deltamethod, se), `tr_rma_model_object_utilities.jl` (formula_rma, model_matrix_rma, fit_call, update_rma,
  simulate_rma), `tr_other_rma_mv_extractor_diagnostic_methods.jl` (anova/cooks_distance/hatvalues for rma.mv;
  without it `anova(::RmaMv)` fails with `isless(::Matrix{Float64}, ::Float64)`),
  `tr_list_rma_vcovmat*.jl` (anova_list, as_data_frame, subset_list_rma), `tr_confint_rma_mv.jl`,
  `tr_matreg_methods.jl`.
- FIXED (2026-11-28, uncommitted): `rma_mv()` dropped every row of V that had an NA anywhere, so on
  dat.craft2003 (via `rcalc()`) it dropped 12 rows instead of R's 9. R's `.anyNAv()` looks only at the columns
  whose diagonal is not NA. The port now does the same (`_mv_anyNAv` in `src/port/rma_mv.jl`; test
  `test/port/runtests_rma_mv_na_v.jl`). deltamethod went from 38 to 2 diffs and matreg from 35 to 2; the remaining
  ones are optimizer-level.
- RESOLVED in the current src: `rma("yi ~ ablat + year", vi; data=dat)` (formula in yi) failed with
  `_tovec(::String)`; it now works (rma.uni L32 matches R, formula.rma runs).
- `robust(::RmaUni; cluster)` returns a Dict with only the robust components. beta, tau2, I2, QE, k, p,
  fit.stats ... are absent (23 values).
- `regtest()` returns a Dict with only `fit.beta`, `fit.se`, `fit.tau2`; there is no `fit` component (261 values).
- `trimfill()` returns a Dict, not an rma object. `RmaGlmm` has no `ddf`.
- `cumul(res; transf=exp, order=year)` for a fit with a NA in yi and a subset: BoundsError (cumul L50). The
  exported `cumul` (Dict) does not work with `plot_cumul`; the unexported `w3_cumul` takes a permutation, not R's values.
- `forest_default_trace(...; ci_lb=, ci_ub=)`: KeyError. `xlim=`/`alim=` vectors are rejected. `header="string"`
  is rejected (a 1-element vector works). A vector `shade=` is not ported.
- S4 `funnel()` lacks level/shade/legend/pch/back (they exist on `funnel_trace`). `funnel_trace(pch=...)` with a
  subset fails on the pch length.
- `plot_selmodel(sel; add=true, col="blue")`: MethodError. `plot_infl(...; slab_style=3)`: NotImplementedInPort.
- `summary(es; transf=exp)` stores the CI bounds under "ci.lb"/"ci.ub", so `.ci_lb` returns `nothing`.
  `Escalc` `.ci_lb` does not map to "ci.lb".
- `escalc(data=::HelperFrame)` (the `conv_*` result type) is rejected; `conv_*` are keyword-only and return HelperFrame.
- Formula `scale(x)`: NotImplementedInPort. Character factor levels are always alphabetical (no level order),
  and `HFactor` is rejected.
- `emmprep(::RmaUni)` has no method (only `emmprep_args`). `leave1out(res; cluster=)` exists only in
  `Metafor.W4Influence`. There is no `profile()` generic (use `profile_rma_uni`).
- `matreg(2, 1; R=...)` with a scalar x: "Cannot invert R[x,x] matrix" (`x=[1]` works).
- `simulate_rma` returns a NamedTuple, not a data frame. `to_long` returns RFactor columns that cannot be iterated.

## Files

- Scripts: `examples/rd/*.py` (94) and `Metafor.jl-m2/examples/rd/*.jl` (94).
- Harness (`examples/rd/_harness/`):
  - `r_record.R` records R's numbers.
  - `rdrec.py` and `Metafor.jl-m2/examples/rd/_harness/rdrec.jl` record the port's numbers.
  - `pyserver.py`, `jlserver.jl` and `run.sh` are a one-process-per-language queue.
  - `run_all.sh` runs everything, then `compare.py` compares, and `check_comments.py` checks the comments.
- R outputs and port outputs: `examples/rd/_r_outputs/`, `examples/rd/_out/`. Both are git-ignored and hold
  numbers only.
