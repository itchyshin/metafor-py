# Parity guards 1, 2 and 6: first run (2026-11-28)

Rose's process guards 1, 2 and 6 (`ROSE-GAPS.md` section 4), built as new files and run once each.
The manifest comes from R, not from our code: the pinned metafor 5.3-4 source
(`metafor-0031b3e`) and `getNamespaceExports("metafor")` from the private 5.3-4 library.
All data are simulated. Gaps are recorded here, not fixed. The Wave 1 lanes own the fixes.

## What was built

| Guard | Files | Run |
|---|---|---|
| 1. Manifest | `tools/parity_manifest.py` (parse R, merge probes), `tools/parity_probe_py.py`, Julia `test/parity/parity_probe.jl`, `tools/parity_manifest_check.py` | `parity/manifest.csv`, 1849 rows. Checker: **OK**, no empty status, all in the closed list, not stale |
| 2. Smoke matrix | `tools/parity_smoke_r.R` (R oracle), `tests/parity/smoke_lib.py`, `tests/parity/test_smoke_matrix.py`, Julia `test/parity/smoke_lib.jl`, `test/parity/runtests_smoke_matrix.jl` | Python: 141 passed, 13 failed, 6 skipped (130 s). Julia: 233 passed, 69 failed (about 3 min; two assertions per row) |
| 6. Messages | `tools/message_parity_check.py` | `parity/messages.csv`, 2366 R calls, 1269 unique messages |
| Report | `tools/parity_report.py` | the tables below |

Where it ran: the R oracle and the message check locally (R and stdlib Python only). Both probes
and both smoke tests on Totoro in `~/parity-mirror` (a `totoro_run_all` run was live in
`~/metafor-mirror`), one process at a time, `nice 10`, `OPENBLAS_NUM_THREADS=1`. Python 3.12 venv
with matplotlib 3.11; Julia 1.12.6 (juliaup default there, not 1.13.3).

To rerun, in order:
1. `Rscript tools/parity_smoke_r.R <pinned>/NAMESPACE parity/r_smoke.tsv` (about 3 min)
2. `python3 tools/parity_manifest.py names` (writes `parity/port_names.txt`)
3. Python probe: `PYTHONPATH=src python tools/parity_probe_py.py`; Julia probe:
   `julia --project=. test/parity/parity_probe.jl <py>/parity/r_smoke.tsv <py>/parity/port_names.txt <py>/parity`
4. `python3 tools/parity_manifest.py && python3 tools/parity_manifest_check.py`
5. `python3 tools/message_parity_check.py`

## How statuses are decided

- **s3method**: the smoke call. `works` when the R name succeeds through the public name and the
  result prints through the user path; also `works` when R and the port both stop. `works-different`
  when the port returns a result where R stops, or the call works but does not print R-style.
  `refused (D-n)` only for `NotImplementedInPort` whose message cites a decision ID. Otherwise `missing`,
  and the note lists any class-specific function that does the job ("working code under another name").
- **export**: the public name exists (presence only). An R method such as `print.rma.uni` with no
  port twin is `works-different` when its S3 row works through the generic.
- **rd_topic**: every usage entry resolves (by name or through a working S3 row).
- **rd_arg**: the argument is in the signature of the public function or of the internal
  implementation it dispatches to; `works-different` when only `**kwargs`/`kw...` would take it
  (effect not verified; guard 4 is the follow-up).

## Caveats (what this does not cover)

- `rma` class rows are exercised on an `rma.uni` fit only; each row uses default arguments only.
- Presence and signature checks do not show that an export or argument behaves like R.
- R's own oracle fails for `coef`, `vcov` and `print` on `deltamethod`: the Suggests package
  `calculus` is not in the pinned library (no installs). Those rows are treated as "R succeeds".
- No row is `refused`: no port error cites a decision ID. `gosh` with random subsets, `qqnorm`
  envelopes, `reporter` (Julia) and `vif(sim=)` (Python) raise not-ported errors without a D-ID, so
  they count as `missing` until a decision is recorded (guard 11).
- Julia's `internal_args` column came back empty, so Julia dispatcher arguments (forest, funnel,
  addpoly) fall back to `works-different` via `kw...` more often than Python's.
- Message parity is text presence in source (fragments of 3+ word characters, normalised), not
  behaviour. `tests/crosslang/test_errors_*` covers behaviour for 129 cases.

## Top missing items

Python (13 smoke rows): no public `head`, `tail`, `aggregate`, `cbind`, `rbind`, `points`,
`simulate` (each exists as a class-specific function such as `head_list_rma`, `points_regplot`);
`coef`/`vcov` reject `deltamethod`, `summary.rma` and `permutest` objects; `obj[0:2]` on a list.rma
fails; `plot(vif(sim=...))` not ported.

Julia (33 smoke rows): no exported `plot`, `points`, `tail`, `formula` (ten `plot_*` names exist);
`forest`/`funnel`/`addpoly` have no vector (default) method; `forest` on cumul results; `coef` on
`SummaryRma` and `PermutestRmaUni`; `head`/`as_matrix`/`as_data_frame`/indexing on list.rma results;
escalc `$<-`/`cbind` do not recycle a scalar; `update` needs a call component; `labbe` on rma.mh;
`gosh`, `qqnorm` envelope and `reporter` not ported; `vif(sim=)` keyword missing.

Messages: 263 `stop`/`warning` texts are absent from both ports; the largest clusters are in
`rma.mv.r` (42), `confint.rma.mv.r` (27), `rma.uni.r` (16) and `escalc.r` (15). Full list:
`parity/messages.csv` (filter `python==absent`).

## Manifest counts (1849 rows)

| Kind | Rows | Py works | Jl works | Py works-different | Jl works-different | Py refused | Jl refused | Py missing | Jl missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| export | 279 | 148 | 143 | 126 | 110 | 0 | 0 | 5 | 26 |
| s3method | 160 | 147 | 124 | 0 | 3 | 0 | 0 | 13 | 33 |
| rd_topic | 114 | 108 | 105 | 5 | 7 | 0 | 0 | 1 | 2 |
| rd_arg | 1296 | 1179 | 1052 | 62 | 155 | 0 | 0 | 55 | 89 |

## Python: generic-by-class rows not working (13 of 160)

| Generic | Class | Status | Note |
|---|---|---|---|
| `[` | `list.rma` | missing | AttributeError: 'slice' object has no attribute 'replace'; port has getitem_escalc |
| `aggregate` | `escalc` | missing | AttributeError: metafor has no public 'aggregate'  R name 'aggregate'; port has aggregate_escalc |
| `cbind` | `escalc` | missing | AttributeError: metafor has no public 'cbind'  R name 'cbind'; port has cbind_escalc |
| `coef` | `deltamethod` | missing | TypeError: Argument 'object' must be an object of class "rma".; port has coef_deltamethod |
| `coef` | `summary.rma` | missing | TypeError: Argument 'object' must be an object of class "rma".; port has coef_deltamethod |
| `coef` | `permutest.rma.uni` | missing | TypeError: Argument 'object' must be an object of class "rma".; port has coef_deltamethod |
| `plot` | `vif.rma` | missing | NotImplementedError: vif sim=...  is not ported  random permutations; R's sample .; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_pr |
| `points` | `regplot` | missing | AttributeError: metafor has no public 'points'  R name 'points'; port has points_regplot |
| `head` | `list.rma` | missing | AttributeError: metafor has no public 'head'  R name 'head'; port has head_escalc, head_list_rma |
| `tail` | `list.rma` | missing | AttributeError: metafor has no public 'tail'  R name 'tail'; port has tail_list_rma |
| `rbind` | `escalc` | missing | AttributeError: metafor has no public 'rbind'  R name 'rbind'; port has rbind_escalc |
| `simulate` | `rma` | missing | AttributeError: metafor has no public 'simulate'  R name 'simulate'; port has simulate_rma |
| `vcov` | `deltamethod` | missing | TypeError: Argument 'object' must be an object of class "rma".; port has vcov_deltamethod, vcov_mat |

Missing exports (5): `[.list.rma`, `coef.permutest.rma.uni`, `coef.summary.rma`, `metafor.news`, `plot.vif.rma`

Missing Rd arguments: 55 rows. Most frequent: `...` (25), `digits` (10), `progbar` (2), `parallel` (2), `ncpus` (2), `cl` (2), `signif.stars` (2), `signif.legend` (2), `infonly` (1), `tol` (1), `zero` (1), `na` (1), `i` (1), `j` (1), `ret.fit` (1)

Topics with most missing arguments: methods.vcovmat (7), influence.rma.mv (4), print.permutest.rma.uni (4), print.regtest (3), print.rma (3), residuals.rma (3), baujat (2), blup (2), cumul (2), influence.rma.uni (2)

Rd topics with no resolving usage entry (1): metafor.news

## Julia: generic-by-class rows not working (33 of 160)

| Generic | Class | Status | Note |
|---|---|---|---|
| `[` | `list.rma` | missing | KeyError: KeyError: key  1:2, Colon  not found |
| `$<-` | `escalc` | missing | MethodError: MethodError: no method matching _norm ::Int64  The function `_norm` exists, but no method is defined for this combination of argument typ |
| `addpoly` | `default` | missing | MethodError: MethodError: no method matching forest ::Vector{Float64}; vi::Vector{Float64}  The function `forest` exists, but no method is defined for |
| `as.data.frame` | `list.anova.rma` | missing | MethodError: MethodError: no method matching round ::Vector{Int64}, ::RoundingMode{:Nearest}  The function `round` exists, but no method is defined fo |
| `as.data.frame` | `list.rma` | missing | KeyError: KeyError: key "vif" not found; port has as_data_frame_anova, as_data_frame_confint, as_data_frame_list_anova, as_data_frame_list_confint, as |
| `as.matrix` | `list.rma` | missing | MethodError: MethodError: no method matching as_matrix ::Metafor.W4Influence.PropDict  The function `as_matrix` exists, but no method is defined for t |
| `cbind` | `escalc` | missing | MethodError: MethodError: no method matching _norm ::Int64  The function `_norm` exists, but no method is defined for this combination of argument typ |
| `coef` | `summary.rma` | missing | MethodError: MethodError: no method matching coef ::SummaryRma  The function `coef` exists, but no method is defined for this combination of argument  |
| `coef` | `permutest.rma.uni` | missing | MethodError: MethodError: no method matching coef ::PermutestRmaUni  The function `coef` exists, but no method is defined for this combination of argu |
| `forest` | `default` | missing | MethodError: MethodError: no method matching forest ::Vector{Float64}; vi::Vector{Float64}  The function `forest` exists, but no method is defined for |
| `forest` | `cumul.rma` | missing | MethodError: MethodError: no method matching forest ::Metafor.RResult{:cumul}  The function `forest` exists, but no method is defined for this combina |
| `formula` | `rma` | missing | ErrorException: Metafor exports no 'formula'  R name 'formula'; port has formula_rma |
| `funnel` | `default` | missing | MethodError: MethodError: no method matching funnel ::Vector{Float64}; vi::Vector{Float64}  The function `funnel` exists, but no method is defined for |
| `gosh` | `rma` | missing | NotImplementedInPort: NotImplementedInPort: gosh  with random subsets depends on R's RNG and is not ported. |
| `labbe` | `rma` | missing | ArgumentError: ArgumentError: Information needed to construct the plot is not available in the model object  pass the 2x2 tables via 'tables' . |
| `plot` | `cumul.rma` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `gosh.rma` | missing | NotImplementedInPort: NotImplementedInPort: gosh  with random subsets depends on R's RNG and is not ported.; port has plot_cumul, plot_gosh, plot_infl |
| `plot` | `infl.rma.uni` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `permutest.rma.uni` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `profile.rma` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `vif.rma` | missing | MethodError: MethodError: no method matching vif ::RmaUni; sim::Int64, seed::Int64  This method does not support all of the given keyword arguments  a |
| `plot` | `rma.mh` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `rma.peto` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `rma.uni` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `plot` | `rma.uni.selmodel` | missing | ErrorException: Metafor exports no 'plot'  R name 'plot'; port has plot_cumul, plot_gosh, plot_infl, plot_permutest, plot_profile, plot_rma, plot_rma_ |
| `points` | `regplot` | missing | ErrorException: Metafor exports no 'points'  R name 'points'; port has points_regplot |
| `print` | `list.anova.rma` | missing | MethodError: MethodError: no method matching round ::Vector{Int64}, ::RoundingMode{:Nearest}  The function `round` exists, but no method is defined fo |
| `print` | `gosh.rma` | missing | NotImplementedInPort: NotImplementedInPort: gosh  with random subsets depends on R's RNG and is not ported.; port has print_deltamethod, print_escalc, |
| `head` | `list.rma` | missing | MethodError: MethodError: no method matching head ::Metafor.W4Influence.PropDict  The function `head` exists, but no method is defined for this combin |
| `tail` | `list.rma` | missing | ErrorException: Metafor exports no 'tail'  R name 'tail'; port has tail_list_rma |
| `qqnorm` | `rma.uni` | missing | NotImplementedInPort: NotImplementedInPort: qqnorm envelope=true  draws random simulations from R's RNG  reps = 1000  and is not ported; use envelope= |
| `reporter` | `rma.uni` | missing | NotImplementedInPort: NotImplementedInPort: reporter : the checks passed, but generating and rendering the R Markdown report  rmarkdown, pandoc, fores |
| `update` | `rma` | missing | ArgumentError: ArgumentError: Need an object with call component.; port has update_formula, update_rma |

works-different: `as.data.frame.anova.rma` (call works but the result does not print R-style: no show method defined in Metafor for RFrame); `as.data.frame.vif.rma` (call works but the result does not print R-style: no show method defined in Metafor for RFrame); `confint.rma.uni.selmodel` (call works but the result does not print R-style: no show method defined in Metafor for ListSelmodelCon

Missing exports (26): `$<-.escalc`, `[.list.rma`, `as.data.frame.list.anova.rma`, `cbind.escalc`, `coef.permutest.rma.uni`, `coef.summary.rma`, `forest.cumul.rma`, `forest.default`, `funnel.default`, `gosh.rma`, `labbe.rma`, `metafor.news`, `plot.cumul.rma`, `plot.gosh.rma`, `plot.infl.rma.uni`, `plot.permutest.rma.uni`, `plot.profile.rma`, `plot.rma.mh`, `plot.rma.peto`, `plot.rma.uni`, `plot.rma.uni.selmodel`, `plot.vif.rma`, `print.gosh.rma`, `print.list.anova.rma`, `qqnorm.rma.uni`, `reporter.rma.uni`

Missing Rd arguments: 89 rows. Most frequent: `...` (32), `digits` (12), `fonts` (3), `vi` (2), `sei` (2), `subset` (2), `signif.stars` (2), `signif.legend` (2), `progbar` (1), `method` (1), `object` (1), `ci.lb` (1), `ci.ub` (1), `preddist` (1), `predlim` (1)

Topics with most missing arguments: funnel (12), print.escalc (9), forest.default (7), methods.vcovmat (7), forest.rma (4), print.matreg (4), print.permutest.rma.uni (4), print.gosh.rma (3), print.regtest (3), baujat (2)

Rd topics with no resolving usage entry (2): metafor.news, print.gosh.rma

## Message parity (1269 unique R messages)

| Kind | Rows | Py present | Py partial | Py absent | Jl present | Jl partial | Jl absent |
|---|---:|---:|---:|---:|---:|---:|---:|
| message | 55 | 24 | 3 | 28 | 8 | 2 | 45 |
| mstyle$message | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| mstyle$verbose | 48 | 23 | 6 | 19 | 24 | 5 | 19 |
| stop | 1003 | 689 | 60 | 254 | 664 | 66 | 273 |
| warning | 162 | 120 | 3 | 39 | 119 | 2 | 41 |

R files with most messages absent from both ports: rma.mv.r (42), confint.rma.mv.r (27), rma.uni.r (16), escalc.r (15), reporter.rma.uni.r (14), rma.glmm.r (14), vcalc.r (11), contrmat.r (10), forest.cumul.rma.r (10), to.wide.r (10), vif.rma.r (8), addpoly.default.r (7)
