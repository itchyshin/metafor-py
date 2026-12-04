# Phase 2 report: Python, plot functions (PLOTS lane, 2026-12-03)

Fresh run against R 4.6.0, metafor 5.3.4 (`/Users/z3437171/metafor-work/Rlib-5.3-4`; `make_plots.R` asserts the version). Nothing committed; no src/, generator, old record or docs-port file touched. Files are in `planning/w5/py-plots/`.

## Step 1: what R returns and computes per plot function
Written down before the comparison in `py-plots/CONTRACT.md` (from running R, `ret_names.R`, and the R source). In short: forest.* returns a list (xlim, alim, at, ylim, rows, cex, cex.lab, cex.axis, ilab.xpos, ilab.pos, textpos; plus areas for forest.rma); funnel, radial, labbe, baujat return a data frame of the plotted points (x, y, slab, ids and for labbe cex, pch, col, bg); qqnorm.rma returns list(x, y); plot.infl.rma.uni and plot.rma.* return NULL; plot.cumul returns data.frame(estim, yval, col); cumul() returns the list.rma object; regplot returns (slab, ids, xi, yi, pch, psize, col, bg, label, order, pred). Because several functions return little, every plot is compared through the recorded graphics calls: every primitive R calls (plot, points, lines, segments, text, polygon, axis, mtext, abline, rect, legend, layout, ...) in order, with all arguments R passes (coordinates, limits, labels, colours, pch, cex), plus `par("usr")`, plus the return value.

## Files
| file | what |
|---|---|
| `make_plots.R`, `make_plots.log` | R side: 254 cases through the trace harness (planning/w3/trace-lib.R); writes `oracle-plots-fresh.json.gz` (58 MB, long polygons) |
| `run_plots.py`, `run_plots.log`, `out-py-plots.json` | Python runner (draws every figure with Agg, `draw=True`) and per-case results |
| `make_record.py` -> `record-plots-py-fresh.json` | record with counts computed from the outputs, including the `struct_proposal_for_gen_py` block; `group-counts.json` |
| `repro_na.py`, `repro_na.R` | minimal reproduction for the na.action items |

Re-run: `Rscript make_plots.R` (22 s), then from the worktree `PYTHONPATH=src MPLBACKEND=Agg python3 run_plots.py` (about 55 s), then `python3 make_record.py`. No run needed Totoro.

## Tolerance (written before the run, one per kind, never loosened)
Numbers: |py - R| <= 1e-12 + 1e-10 |R| for every recorded argument, `usr` and return field. Strings, labels, flags exact. NA positions exact. Errors: both stop, same text after whitespace normalisation and unifying quote characters (R writes "x", the port 'x'). Warnings recorded, not counted. No per-case override and the port's own fits are used (REML and moderator fits are not given R's estimates). Non-vacuity: a 1e-9 relative change in one value is flagged, 1e-11 passes. Counts add up: 232 + 22 = 254.

## Counts
| group | R cases | of which R errors | pass | fail | R errors with same text |
|---|--:|--:|--:|--:|--:|
| forest (forest.rma, forest.default) | 53 | 11 | 51 | 2 | 10 |
| funnel (funnel.rma, funnel.default) | 43 | 7 | 42 | 1 | 6 |
| radial | 16 | 3 | 15 | 1 | 2 |
| labbe | 15 | 2 | 15 | 0 | 2 |
| baujat | 15 | 1 | 15 | 0 | 1 |
| qqnorm (envelope off) | 19 | 3 | 18 | 1 | 3 |
| plot.infl | 13 | 2 | 13 | 0 | 2 |
| cumulative: forest.cumul, plot.cumul (5 yaxis), cumul list | 29 | 6 | 29 | 0 | 6 |
| regplot | 24 | 3 | 22 | 2 | 3 |
| plot.rma (4 panel and qqplot) | 9 | 1 | 1 | 8 | 0 |
| na.action paths (exclude, pass, fail, invalid) | 18 | 2 | 11 | 7 | 1 |
| total | 254 | 41 | 232 | 22 | 36 |

8,178,604 numbers compared. Largest gap among passing comparisons: absolute 8.8e-9 (on large values), relative 9.3e-11 (values with |R| > 1e-6); i.e. inside the tolerance. 53 labels that R gives as `expression(...)` are compared only when the port records the same deparsed text and are otherwise not compared (they are not counted as passes or failures per label). R warned in 25 cases; the port warned where R was silent in 0, and was silent where R warned in 2 (`i.layout`: "Argument 'layout' has been deprecated."; `c.list.order`: "Use of order() in the 'order' argument is probably erroneous.").

## Discrepancies (R is truth; none hidden, none fixed)
Real differences in the port (15 cases):
1. **na.exclude and na.pass in forest and cumulative plots** (`n.exclude.forest`, `n.pass.forest`, `n.exclude.cumul`, `n.pass.cumul`). Repro: `set_na_action("na.exclude"); r = mf.rma([.2,nan,.4,.1,.5,.3], [.04,.05,.03,.02,.06,.02], method="DL"); mf.forest(r)["rows"]`. R keeps the NA study as an empty row (rows 1:6, ylim -2 to 9, plot.cumul yval has an NA); the port gives rows 1:5, ylim -2 to 8 (na.omit behaviour). Same for `forest(cumul(r))` and `plot(cumul(r))` (port ylim 0 to 0 where R spans 16 rows). funnel, radial, baujat, qqnorm and regplot agree under both options (10 cases pass). Repro files: `repro_na.py`, `repro_na.R`.
2. **forest of a moderator model under na.exclude / na.pass** (`n.*.forest.mods`): R draws it; the port stops with `ValueError: NumPy boolean array indexing assignment cannot assign 6 input values to the 5 output values where the mask is true`. Same repro file (`rma(yi, vi, mods=~x)` with an NA in yi).
3. **plot.rma, radial panel** (7 cases `p.DL, p.qq, p.FE, p.na, p.k2, p.ties, p.REML`). Repro: `plot(rma(yi, vi, method="DL"))`; in R the z-axis label of the radial panel is drawn with `mtext(..., cex = par("cex") * cex.lab)`, par("cex") is 0.83 in the 2 x 2 layout, so R records cex 0.83; the port records 1 (radial has no par_cex argument, unlike forest). Everything else in the 80+ recorded calls of each panel agrees. Standalone `radial()` agrees (par cex 1). `p.qq` has a second difference, the random envelope of qqnorm (R's RNG, not comparable).
4. **Invalid options not rejected**: `n.bad.option` (R stops with "Unknown 'na.action' specified under options()." in forest.rma; the port draws), `r.err.zlim` (`radial(res, zlim=c(1,2,3))`: R stops with "invalid 'ylim' value", the port draws), `p.err.qq` (`plot(res, qqplot="foo")`: R stops "argument is not interpretable as logical"; the port draws). The port is more lenient; R's second and third messages come from base R internals.
5. **Error text when a non-numeric first argument is given** (`f.err.chr`: `forest("a")`, `u.err.mh`: `funnel("a")`). R: "Must specify either 'vi', 'sei', or ('ci.lb','ci.ub')." and "Must specify the 'vi' or 'sei' argument."; port: "could not convert string to float: 'a'". Both stop.
6. **Moderator model with an uncentred year** (`f.mods2`, `g.mod2`, `g.mod.index`; `mods = ablat + year`, DL): the confidence-band polygon coordinates differ from R by relative 1.0e-10 to 1.8e-10, just above the 1e-10 tolerance (the fit itself is close; the same ill-conditioned X'WX as the Phase 1 influence report). Repro: `forest(rma(yi, vi, mods=~ablat+year, method="DL"))` polygon x[17033], R -0.495794509448451, port -0.495794509397871. Not hidden, not loosened.
Not a port defect:
7. `q.label.out` (and the qqnorm part of `p.qq`): `label="out"` forces R's simulated envelope, which is random; the two languages use different generators. Counted as a failure above because no comparison is possible. Excluding it, 21 failures.
Notes (counted as passes or not counted):
- `qqnorm(res, label="foo")` is an R fault: R stops with "object 'temp.lb' not found" (an internal variable). The port reproduces this message, so the case passes; the fix lanes should not copy it.
- `digits`: R's `digits=1` is a double, so R keeps trailing zeros on axis labels ("-3.0"), whereas `digits=1L` drops them. The port follows this with Python float versus int, so Python `forest(res, digits=1)` gives "-3" where R `digits=1` gives "-3.0". The harness therefore passes `digits=1.0` and `3.0`. This is a language semantics trap, not counted as a failure.
- Harness faults found and fixed before the recorded run (about a third of the first failures, as in the pilots): `escalc` vectors carry `measure` and `ni` attributes in R (axis labels and funnel `ni`); the R side now passes plain vectors with `measure="RR"`; R-side `no method` dispatch cases and a `lim=NULL` call removed; a harness that overwrote `qqnorm` in R's traced namespace made `plot(res, qqplot=TRUE)` recurse and is now dispatched.

## Covered
forest.rma (DL, REML, FE, knha, transf, atransf, order by name and vector, showweights, addpred, ilab, moderators, xlim/alim/at/refline/annotate/cex/rows/efac/col, NA, k = 1, k = 2, ties, zero variance), forest.default (yi/vi, sei, ci.lb/ci.ub, NA, k = 1, k = 2, ties, zero variance, psize), funnel.rma and .default (all 10 yaxis values, level vectors, refline, addtau2, moderators, limits, legend, NA, k = 1, k = 2, ties), radial, labbe (RR, OR, RD, ci, pi, flip, NA cell, zero cells, k = 1, 2, ties), baujat (symbols, limits, NA, k = 1, 2, FE, moderators), qqnorm (rstandard, rstudent, label, NA, k = 1, 2, ties; envelope off), plot.infl (panels, dfbs, slab.style, logcov, layout, NA, k = 2, ties), forest.cumul and plot.cumul (5 yaxis, order, transf, NA, k = 1, 2, ties) and the cumul() list, regplot (CI, PI, xvals, label, transf, atransf, psize, factor-free multi-moderator, NA, k = 2, ties), plot.rma (4 panel, qq), invalid inputs (41 R errors), na.action exclude/pass/fail.

## NOT covered
The simulated qqnorm envelope (random; the old suite compares it in distribution), rma.mv, rma.glmm, rma.ls, rma.mh/rma.peto, selmodel and trimfill objects as plot inputs (earlier suites cover them against R, not re-run here), addpoly, gosh (excluded), llplot, profile and permutest plots, plot.vif, a fresh comparison of the matplotlib rendering, interactive features, factor moderators in regplot, `forest(..., predstyle="dist"/"shade")`, `showweights` with rma.mv, par(mfrow) states other than the default, graphical arguments passed through `...` (col, lwd on every primitive; only those in the cases above), `transf` with a user function in funnel/forest on non-RR measures. Input specs are new (not the earlier suites' case lists) but share the BCG data set with them.

## Time
About 60 minutes from the first command (contract and R oracle 15, harness and first run 15, fixing harness faults and tolerance bookkeeping 15, na.action cases, record and report 15).
