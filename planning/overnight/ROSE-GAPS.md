# Rose gap ledger: what an R metafor user gets that we do not give

Date: 2026-11-28. Author: Rose (closer). Scope: the Python port (`metafor-py-m2`, package `metafor`) and the Julia port (`Metafor.jl-m2`, module `Metafor`), measured against R metafor 5.3-4 (pinned source `metafor-0031b3e`).

Evidence status: this ledger merges 161 gaps that five probe lenses confirmed (print-summary, interfaces, methods, docs-site, datasets-examples, errors-warnings-messages, numerics-options, plots). Rose did not re-run the probes. Rose read the site checker (`docs-port/check.py`) and the test tree, and checked one licence field (metadat `DESCRIPTION`: `License: GPL (>= 2)`). Three items are inferred from source and not run: EWM-10, DS-16, P21. They are marked "inferred" below.

ID note: two lenses both used `G10` to `G23`. In this file the methods lens is `M-G01` to `M-G23` and the docs-site lens is `D-G1` to `D-G23`. All other IDs are unchanged.

## 1. The class of mistake and why it kept happening

**The class.** We shipped things that look complete but silently lack what an R metafor user gets from R metafor. The user types the R command (`print(res)`, `confint(res)`, `forest(res)`, `rma(yi, vi, data = dat)`, `?rma.mv`) and gets a stub, a raw dict, a misleading error, a silently ignored argument, a wrong default, or, worst, a number that looks right and is not (confint of a selection model reports the unadjusted CI; `predict(mv, transf = exp)` returns log values; `subset = c(1, 2, 3)` picks different studies in `escalc` and `rma`). The translated mathematics is mostly correct. What is missing is the layer R users actually touch: S3 dispatch from one generic name to every model class, print methods as the default display, argument defaults, argument names, warnings and messages, help text with examples, and the example data.

**Root cause in our process.** Five habits made this inevitable, and each one hid the others.

1. *The unit of work was a source file, not a user command.* Lanes translated R files into port files (the `w3_`, `w4_`, `tr_` prefixes are the waves). S3 dispatch and printing are glue that sits between files: `print.rma.mv` was translated into `render_rma_mv`, but hooking it to `__repr__` or `Base.show` was nobody's file. The public surface (`__init__.py`, `Metafor.jl`, the generics in `uni_methods.*`) had no owner, so working code (`confint_rma_mv`, `rtext_mv`, `print_rma_glmm`, `forest_default`) was never wired to the R name.
2. *Tests and parity reports call internal names.* For example, `tests/port/test_tr_print_rma_mv.py` tests the renderer directly. The ledger turned green while `print(res)` stayed a one-line repr. Verification measured "the translated function returns R's numbers", never "R's call returns R's result".
3. *"Not ported" and "accepted, ignored" counted as honest end states.* `NotImplementedInPort` on a default call (qqnorm envelope, gosh random subsets) and arguments stored but never used (`verbose`, `digits`, `legend`, `nearpd`, optimizer `control`) passed review because each was labelled. A label in the source does not reach a user at the REPL.
4. *The site checker checks the site against itself, never against R.* `check.py` verifies links, labels, wording and status consistency. It has no notion of R's Rd topics, arguments, examples or figures. The site was generated from short code docstrings, so whatever the code lacked, the site lacked too, and the checker could not see it.
5. *A blocking decision was parked, not escalated.* "Dataset licences unresolved" stopped all example data, which in turn stopped every R example, which removed the main way anyone would have noticed the first four habits.

The user is right that this is not hard: R metafor already did the thinking. Most fixes below are wiring that already exists (size S). The work was never difficult. It was never measured from the user's seat.

## 2. Prioritised gap ledger

Severity: B = blocking, Mj = major, Mn = minor. Size: S under half a day, M one to two days, L more than two days. Language: Py, Jl, Both. Rows merge duplicates from different lenses. Every one of the 161 IDs appears once.

### P0: the first commands an R user types, or a silently wrong number

| IDs | Lang | What R gives | What we give | Impact | Sev | Proposed fix | Size |
|---|---|---|---|---|---|---|---|
| PS-01, PS-02, PS-24, M-G14 | Both | `print`/`summary` of rma.mv: variance components, Q test, coefficient table, fit statistics | One-line repr; no `.summary()` in Py; Jl `summary(mv)` returns the string "RmaMv" | The default ecology model shows no SEs, p-values or variance components | B | Wire the existing `render_rma_mv` / `render_summary_rma_mv` and `rtext_mv` to `__repr__`/`__str__`/`summary()` and `Base.show(::MIME"text/plain")` | S |
| PY-confint-selmodel-wrong-dispatch | Py | `confint(sel)` gives profile CIs for tau^2 and delta | Prints the selection tau^2 next to the unadjusted model's CI, which can exclude the estimate | Silently wrong interval in a bias analysis | B | Add a selmodel branch in `confint()` that calls `confint_selmodel` | S |
| PY-predict-rma_mv-drops-transf | Py | `predict(mv, transf = exp)` back-transforms | `transf`, `targs`, `digits`, `vcov` not forwarded; log values returned as ratios | Silently wrong pooled lnRR ratio | B | Forward all named arguments to `predict_rma_mv`, and test with `transf=exp` against R | S |
| IF-01 | Py | `subset` is 1-based (negative drops) in every fitter | escalc, rma_mv, rma_mh are 1-based; rma and rma_glmm are 0-based; `subset=[-1]` keeps the last study | Model fitted to the wrong studies, no warning | B | One helper (`.chksubset` semantics) used by every fitter; decision for Shinichi: R's 1-based rule everywhere (recommended, as all docs copy R) | S |
| PS-03 | Jl | rma.mh / rma.peto print with RR/OR scale results | Whole struct dumped as unlabelled numbers | Pooled RR/OR unreadable | B | Port `print.rma.mh`/`print.rma.peto` as `show` methods | M |
| PS-04, PS-05 | Both | selmodel print with selection test and selection table | Py stops after Model Results; Jl one line | The reason for fitting the model is hidden | B | Wire `render_selmodel` / `rtext_selmodel` as default display | S |
| PS-07 | Py | rma.glmm print block | One-line repr | No SE, CI, heterogeneity tests | B | Wire `print_rma_glmm` to `__repr__`/`__str__` | S |
| PS-08, PS-09, PS-10 | Both | robust print: cluster counts, superscripts, CR1/df footnote | Py mv: one-line repr; Py uni: looks like an ordinary fit; Jl uni: raw Dict; Jl mv: plain RmaMv | Cannot see that robust inference was applied | B | Py: wire renderer for RobustRmaUni/RobustRmaMv; Jl: return a typed `RobustRma` with a `show` method | M |
| PS-06 | Both | trimfill print begins "Estimated number of missing studies on the left side: k0 (SE = ...)" | Py omits the k0 line; Jl returns a Dict | Adjusted estimate reported without the number filled | B | Py: add the line to the trimfill print; Jl: typed result plus `show` (see Jl result-types row) | S Py, M Jl |
| IF-02, DS-7 | Jl | `rma(yi, vi, mods = ~ ablat, data = dat)` with column names and escalc output as `data` | `_tovec(::Symbol)` / `_tovec(::String)` MethodError; Escalc not accepted as data | The standard two-line workflow cannot be written; the workaround can misalign rows | B | Resolve Symbol/String yi, vi, mods, slab against `data`, and accept `Escalc` as `data` | M |
| M-G01, IF-04, M-G16, PY-generic-confint-anova-rma_mv, PS-19 (Py part) | Py | coef, vcov, residuals, weights, ranef, anova, confint, predict dispatch on rma.mv and robust fits | TypeError "must be an object of class rma"; working code hidden under `confint_rma_mv`, `anova_mv`, `ranef_mv` and others | Every follow-up step on a multilevel model fails with a false message | B | One class-dispatch table in the generics that routes to the existing `*_mv` functions; extend to robust fits | M |
| JL-generic-confint-mv-selmodel, M-G07, PS-19 (Jl part), IF-05 (confint, profile part) | Jl | `confint(mv)`, `profile(mv)`, `rstudent(mv)`, `confint(sel)` | `_confint_uni(::RmaMv)` MethodError; `confint_rma_mv` needs `refit` with no default; `rstudent` FieldError; no `profile` generic; `predict(mv)` returns a raw NamedTuple | No CI for sigma^2 in a multilevel model | B | Add `confint`/`profile` methods for RmaMv and RmaUniSelmodel, default `refit=false`, fix `rstudent` field, wrap predict output in a printable type | M |
| M-G03, P01, P11, M-G15 (forest part) | Both | `forest()` for rma.mv, rma.mh, rma.peto, rma.glmm, selmodel | Py: NotImplementedInPort for mv, KeyError `pi_lb` for mh/peto, TypeError for glmm; Jl: MethodError (only RmaUni) | No forest plot for the main model of most papers | B | Port `forest.rma` class branches; Jl `forest_trace` already supports some classes, so route the R name to it | L |
| P02 | Both | `addpoly(res_sub, row = ...)` adds polygons to the open forest plot | Py: "needs the trace"; Jl: draws into a new empty recorder | Subgroup forest plots cannot be built | B | Store forest settings where `addpoly` reads them (Py `_METAFOR`; Jl current figure) | M |
| M-G02, P03 (Jl), P07 (Jl), PS-13 (Jl), PS-14 (Jl), PS-15 (Jl ranktest), PS-20, PS-22 (Jl) | Jl | trimfill, robust, cumul, influence, regtest, ranktest, fitstats, blup return classed objects that print and plot | Dict{String,Any} or NamedTuple dumps; `funnel(trimfill(res))`, `forest(cumul(res))`, `plot_cumul` fail | Trim-and-fill funnel (the standard bias figure) and cumulative plots impossible; diagnostics unreadable | B | Typed result structs with `show` methods and the field names R uses; then plot methods take them | L |
| D-G2 | Py | "R metafor" links open the R reference page | 160 pages link to `https://wviechtb.github.io/<code>metafor</code>/...` (404) | The only route to R's argument text is broken | B | Strip markup from the URL builder in `gen.py`; add a checker rule on the href pattern | S |
| D-G1 | Both | Arguments, Details, Value, References, See Also, Examples on every Rd page | Signature plus a short docstring; key functions have no example | Students cannot find what `method=`, `struct=`, `random=` do | B | Already running (Rd to `docs-port/rd/*.json`). Recommendation: build one page per Rd topic, not only per exported name; this closes D-G4, D-G5, D-G7, D-G8, D-G9, D-G12, D-G13, D-G14, D-G15, D-G20 almost for free | L (running) |
| DS-1, IF-07, D-G10, DS-13 | Both | `library(metafor)` attaches metadat; every example has data | No dataset bundled; loaders need CSVs exported from the user's own R; three full datasets are nevertheless committed under tests | No example runs without R; the licence story looks arbitrary | B | Decision for Shinichi: metadat is `GPL (>= 2)` like metafor itself, so bundling the CSVs (with codebook and source citation) looks permissible; per-dataset source rights need a quick check. If approved, ship data plus a loader with no `dir` | M + decision |
| DS-2 | Both | Phylogenetic and spatial examples (dat.moura2021, dat.lim2014, dat.maire2019) with `ape::vcv` | CSV export fails on `phylo` objects; no tree route or vcv equivalent; the site does not say so | Core ecology method cannot be reproduced | B | Ship trees as Newick plus a small `vcv_phylo` (Brownian) helper; until then state the gap on Limitations | M |

### P1: major gaps in reachable functionality

| IDs | Lang | What R gives | What we give | Impact | Sev | Proposed fix | Size |
|---|---|---|---|---|---|---|---|
| EWM-02 | Py | Every warning on every call | Python's default filter shows each warning once per session; points at port source line | Later fits in a loop silently drop studies or predictors | Mj | A `MetaforWarning` category with an "always" filter and `stacklevel` at the user call | S (plus sweep) |
| EWM-03 | Py | `.chkviarg` warns when vi looks like SEs | No check; SEs treated as variances silently | The commonest beginner mistake is uncaught | Mj | Port `.chkviarg` into rma, regtest, ranktest, hettest, fsn, tes, conv.delta | S |
| PS-13 (Py), PS-14 (Py), PS-15 (Py), PS-16, PS-18, PS-22 (Py) | Py | influence, regtest, ranktest, fsn, permutest, matreg, fitstats print R tables | Dict reprs (`<regtest {...}>`, `{'tab': ...}`); permutest labels X1/X2 and runs exact 40320 permutations for iter=200 | Egger, influence and permutation results unreadable | Mj | Wire existing `render_*` to `__str__`/`__repr__`; export the R-style Matreg; carry coefficient names into permutest; follow R's exact-versus-approximate rule | M |
| PS-11, PS-17 | Jl | rma.ls print; `anova(full, reduced)` LRT table | One-line RmaLs; struct dump for AnovaLRT | Location-scale and model comparison output unusable | Mj | `show` methods from R's `print.rma.uni` (ls branch) and `print.anova.rma` | S |
| IF-03, M-G04 | Both | `update(res, mods = ~ . + x2)`; `formula(res)` | "Need an object with call component" unless fitted via `fit_call` | Model building by update fails | Mj | Record the call in every exported fitter (a wrapper at export time), so update works by default | M |
| IF-06, PS-21 | Jl (kw), Both (labels) | `robust(res, cluster = study)`, `vcalc(vi, cluster = , obs = , data = )`; vcalc prints a labelled matrix | `cluster` positional only; error says "Must specify cluster" when the user did; vcalc returns a bare matrix | R calls fail with a message that blames the user | Mj | Accept `cluster` as a keyword; accept Symbols plus `data`; return a labelled matrix type | S |
| IF-08, IF-09 | Jl, Py | `digits=` and `setmfopt(digits=)` control printing | Jl ignores both; Py ignores `setmfopt`; five separate `get_digits` copies | Silent formatting failure; inconsistent rounding | Mj | One `get_digits` that reads the fit, then mfopt; delete duplicates | S |
| IF-10 | Both | rma keeps escalc's `ni` attribute | `ni` dropped; `regtest(predictor = "ni")` fails | Sample-size small-study tests fail | Mj | Carry `ni` from Escalc into the fit, as `.getx` does | S |
| IF-11, P12 | Both | `forest(yi, vi)`, `funnel(yi, vi)`, `forest(dat)` | Py: misleading errors although `forest_default` exists; Jl: MethodError | Raw-data plots unavailable | Mj | Dispatch the R name to the default methods (Py internal dispatch; Jl add vector methods) | S Py, M Jl |
| IF-13 | Both | Any R function in mods/scale/random formulas | Fixed list; relevel, ns, scale (Jl), factor of expressions, non-plain random terms refused | Reference level, centring, splines unavailable | Mj | Python: use formulaic/patsy-compatible evaluation for mods; Julia: StatsModels terms; at minimum relevel, scale, I(), poly, ns | L |
| IF-16 | Py | escalc returns a data.frame | Not a DataFrame; `pd.DataFrame(dat)`, `dat.alloc`, `dfround(dat)` fail | Cannot move effect sizes to pandas | Mj | `to_pandas()`, mapping protocol so `pd.DataFrame(dat)` works, attribute access, dfround accepts Escalc | M |
| M-G05 | Py | rma.glmm methods: coef, vcov, fitted, residuals, predict, logLik, AIC, BIC, deviance, nobs, df.residual, fitstats | TypeError on every generic; `fitted`, `deviance` missing | GLMM fits cannot be queried | Mj | Route generics to `w6_glmm_methods`; port fitted and deviance | M |
| M-G06 | Both | coef, vcov, confint, predict, logLik, AIC, BIC, sigma on matreg | Only `matreg_*` or method names | MASEM users cannot use R calls | Mj | Add generic methods | S |
| M-G08, JL-predict-selmodel-crash | Jl | predict, fitted, residuals, anova, confint, forest, funnel on selmodel | FieldError or MethodError | No back-transformed bias-adjusted estimate | Mj | Add the missing fields (`intercept`, `X_f`, `yi_f`, `test`, `k_eff`) and methods | M |
| M-G09, P13, M-G15 (regplot part) | Both | regplot for rma.mv, rma.ls, rma.glmm, selmodel | NotImplementedInPort (Py) or MethodError (Jl) | No bubble plot for multilevel meta-regression | Mj | Port `regplot.rma` class branches | M |
| M-G10, M-G15 (funnel, radial, labbe part) | Jl | funnel for every rma class; radial and labbe for glmm | MethodError for six classes | No funnel plot for a multilevel model | Mj | Route to `funnel_trace` and add class branches | M |
| M-G11, P04, IF-19 | Both | `qqnorm(res)` default draws the simulated envelope | Default call raises NotImplementedInPort | Routine diagnostic errors on first try | Mj | Implement the envelope with the port's own RNG (R's envelope is random too, so match in distribution, not draws); document `seed` | M |
| M-G12, P20 | Both | gosh with random subsets for large k | NotImplementedInPort; Py also rejects `progbar`/`parallel` | GOSH unusable for k above about 20 | Mj | Random subsets with the port RNG; accept and warn on progbar/parallel | M |
| M-G13, P03 (Py), P05 | Py | `plot(cumul(res))`, `forest(cumul(res))`, `plot(influence(res))`, addpoly with trace | AttributeError, KeyError, misleading errors; `forest_cumul` not exported | Cumulative and influence figures fail | Mj | Make `ListRma` results carry `type` and `get`; route `forest` on cumul objects to `forest_cumul` | M |
| P06 | Jl | `plot(...)` draws immediately | `draw=false` default, returns `fig === nothing` silently | User thinks plotting is broken | Mj | Default `draw=true` for the R names | S |
| P07 (Py) | Py | funnel of trimfill draws imputed studies as open circles, returns `fill` | Same symbol for all; no `fill`; `pch_fill` rejected; docstring says not ported but no error | Silently misleading bias figure | Mj | Port the fill branch of `funnel.rma` | S |
| P08, P09, P10 | Both | funnel `legend=`, R colour names (gray55), back/hlines/pch/col/bg, sample-size y axes | Py legend ignored silently; `gray75` ValueError; Jl lacks the arguments, ni axes NotImplementedInPort | R's own funnel example fails | Mj | Port legend (code exists in `w3_funnel.py`); R colour-name table; add Jl arguments | M |
| P14 | Jl | vector colout, pch, psize, colci, shade in forest | NotImplementedInPort | Cannot colour studies by group | Mj | Vectorise these arguments | M |
| JL-predict-RmaMv-missing-kwargs | Jl | predict(mv) with transf, targs, gamma2.levels, addx, vcov, digits | MethodError on `transf` | No back-transformation | Mj | Add the keywords, sharing code with predict(RmaUni) | M |
| JL-method-fallback-list-dropped | Jl | `method = c("REML", "DL")` falls back when REML fails | Only `method[1]` kept; comment wrongly says R does the same | Scripts relying on the safety net stop | Mj | Port the fallback loop (Py already has it) | S |
| JL-rma_mv-subset-not-ported, IF-05 (subset, slab part) | Jl | rma.mv `subset=`, `slab=:author` | NotImplementedInPort; convert error | Subgroup multilevel fits need hand filtering | Mj | Port subset and slab lookup | M |
| BOTH-rma.ls-alpha-bounds-ignored | Both | `alpha.min`, `alpha.max`, `alpha.init` constrain the scale model | Py stores them but never enforces; Jl drops the whole rma.ls control set silently | Constrained fit reported as constrained | Mj | Enforce bounds in the objective; Jl separate rma.ls control dict with R's length checks | M |
| PY-rma_mv-nearpd-ignored | Py | `control = list(nearpd = TRUE)` forces PD matrices | Accepted, never read | R's remedy silently does nothing | Mj | Port `nearPD` (or raise like Julia until ported) | S raise, M port |
| EWM-01, EWM-06, EWM-11 | Both | `verbose=TRUE` prints stage messages and iterations; error messages tell users to use it | Nothing printed in rma, rma_mv, rma_glmm, rma_mh, confint, fsn, Jl trimfill; Py docs imply output exists | Non-convergence cannot be diagnosed | Mj | Port R's `mstyle$verbose` lines per fitter; fix the Py rd notes now | L |
| EWM-04 | Jl | "Models not all fitted to the same data." on AIC/BIC/fitstats | Silent | Invalid AIC comparisons | Mj | Port the check (Py has it) | S |
| DS-3 | Both | Factor level order kept (dat.mccurdy2020) | CSV loses order; alphabetical reference level | Coefficients silently differ from the published analysis | Mj | Ship a level-order sidecar per dataset and apply it in the loader | S |
| DS-4 | Both | 94 Rd example blocks over 60 datasets | 6 worked examples over 2 datasets | No runnable translation for most functions | Mj | Translate every Rd example block (this is also guard G5) | L |
| DS-5, DS-6 | Both | Dataset help pages (codebook, source); getting started on dat.bcg | No dataset pages; getting started uses invented numbers | Students cannot read or cite the data | Mj | Generate dataset pages from metadat Rd; rewrite getting started on dat.bcg | M |
| D-G3 | Py | Arguments, See Also, Examples formatted | NumPy docstrings shown as raw text (114 pages) | Hard to read, no links | Mj | Enable napoleon or numpydoc in the generator | S |
| D-G4, D-G5, D-G7, D-G8, D-G9, D-G12, D-G13, D-G14, D-G15 | Both | misc-models, misc-recs, misc-options, metafor-package, print.* topics, escalc measure table, See Also links, References, transf overview, methods topics, Value sections | Missing or one-line pages | Conceptual guidance, output interpretation and field names absent | Mj | Comes from D-G1 if one page per Rd topic is built; add checker rules (section 4) | M after D-G1 |
| D-G6 | Both | Example figures on plotting pages | No images on either site | Users cannot see what plots look like | Mj | Render the translated examples to PNG at build time | M |
| D-G11 | Both | Citation and authors page; JSS link | None | Students cannot cite correctly | Mj | Citation page from `inst/CITATION`, plus authors page | S |
| D-G16, D-G17 | Both | Diagram article; JSS vignette | No diagram; tutorials written but not built | Learning path invisible | Mj | Build `guides/`; port the diagram (check with site-py/site-jl lanes first) | S |
| D-G18 | Jl | Full-text search | Page titles only | Cannot search for Knapp-Hartung | Mj | Documenter search index or lunr | M |

### P2: minor gaps

| IDs | Lang | What R gives | What we give | Sev | Proposed fix | Size |
|---|---|---|---|---|---|---|
| IF-12 | Jl | `rma(yi ~ x, vi, data)` | MethodError | Mn | Accept a formula string in yi | S |
| IF-14, IF-15 | Py, Jl | na.action options | Always na.omit; Py drops the keyword with a warning | Mn | Port `na.action` for rma.uni and rma.mv | S |
| IF-17 | Jl | `slab = author` in every fitter | Works in escalc only | Mn | Shared column lookup (with IF-02) | S |
| IF-18 | Both | NSE `subset = alloc == "random"` | Confusing BoundsError / IndexError | Mn | Clear error naming the translation; document it | S |
| M-G17 | Both | `profile()` dispatches on every class | Py fails for ls/selmodel; Jl no generic | Mn | Generic method table | S |
| M-G18 | Both | `model.matrix(res)` | Py exports an internal helper under the R name; Jl only RmaGlmm | Mn | Rename the helper; generic to `model_matrix_rma` | S |
| M-G19 | Both | One `plot()` generic | Ten `plot_*` names; `plot_rma` refuses other classes | Mn | Dispatching `plot` | S |
| M-G20 | Both | `emmprep` on every formula fit | Jl no methods; Py refuses rma.mv | Mn | Port remaining branches | M |
| M-G21, P15 | Jl | baujat/labbe from stored 2x2 data | "pass the tables" error | Mn | Store ai..di on RmaMh/RmaPeto/RmaUni fits | S |
| M-G22 | Both | funnel, regplot, qqnorm, permutest on rma.ls | Refused or only `permutest_ls` | Mn | Route generics | S |
| M-G23 | Jl | `reporter(res)` | NotImplementedInPort | Mn | Port the text part; skip rendering | M |
| DS-8, DS-9, DS-12, DS-14 | Both | One loader, one metadat version, consistent examples | Two loader APIs; wrong R command in error; 1.6.0 vs 1.7-2 provenance; two folder names | Mn | One loader name; fix message; record one version; one folder name (moot once bundled) | S |
| DS-10, DS-11, DS-16 | Both | escalc datasets keep class; integers stay integers; logicals stay logical | Plain dicts; float64 IDs; loaders disagree on logicals (DS-16 inferred) | Mn | Sidecar types in the bundled data | S |
| EWM-05 | Both | Null/empty-set CI message | Not printed | Mn | Print the message (both compute `ci_null`) | S |
| EWM-07, EWM-08, EWM-09 | Py | funnel addtau2, regplot pi, forest predstyle warnings | Silent | Mn | Port the three warnings (Jl has them) | S |
| EWM-10 | Py | Saturated-model failure warnings in rma.glmm; QE set to NA | None; `QEconv = True` unconditionally (inferred) | Mn | Port the 11 try sites | M |
| EWM-12 | Both | Progress bars by default | None; Py `progbar=False` default | Mn | Simple progress output; honest rd notes | S |
| EWM-13 | Both | alpha-at-bound warning for rma.ls | None | Mn | Port the check | S |
| EWM-14 | Jl | Choleski fallback warning | None | Mn | Port the warning | S |
| EWM-15 | Jl | Matrix vi uses diagonal with warning | MethodError | Mn | Port `.chkviarg` matrix branch | S |
| EWM-16 | Py | One escalc warning for ZCOR ri=1 | Plus two numpy RuntimeWarnings | Mn | `np.errstate` around the computation | S |
| EWM-17 | Both | Warns when `order()` used in cumul | Cannot detect; silent wrong order | Mn | Warn when `order` is an integer permutation; docstring caution | S |
| BOTH-rma_mv-optimizer-control-discarded | Both | Optimizer controls passed on | Ignored | Mn | Pass to the engine, or warn "ignored" | S |
| BOTH-optimizer-choice-stand-ins | Both | Real optimizer choice | Stand-ins; Jl rma.ls ignores silently | Mn | Document the mapping on every page; warn when a stand-in is used | S |
| JL-rma.ls-tau2max-wall | Jl | rma.ls tau2.max = Inf | rma.uni bounds applied | Mn | Separate rma.ls defaults (Py correct) | S |
| PY-rma_mv-control-key-spelling, JL-control-no-pmatch | Py, Jl | pmatch of control names | Exact dotted keys only; unknown keys dropped silently | Mn | One shared `match_control` with pmatch, underscore aliases, and an "unknown control" warning | S |
| JL-btt-string-literal | Jl | btt as regex | Literal substring | Mn | Use `Regex(btt)` (Py correct) | S |
| JL-rma_mv-tdist-kw | Jl | `tdist=TRUE` alias | MethodError | Mn | Accept and map to `test="t"` | S |
| BOTH-selmodel-optimizer-restricted | Both | Full optimizer list; `type="stepcon"` | BFGS/NM only; stepcon refused | Mn | Add nlminb-equivalent; port stepcon | M |
| PY-rma_glmm-control-subsets-ignored | Py | glmerCtrl, optCtrl used | Ignored silently | Mn | Warn "ignored" per key | S |
| BOTH-rma.ls-link-identity-optbeta | Both | link="identity", optbeta | NotImplementedInPort | Mn | Port constrained fit | M |
| JL-predict-hetvar | Jl | predict `hetvar=` | NotImplementedInPort | Mn | Port (Py has it) | S |
| P16, P17, P18, P19 | Both | predstyle shade/dist, predlim, annosym, tabfig, fonts, graphical `...`, showweights "rowsum" | Refused or TypeError | Mn | Port arguments; map common `par` names | M |
| P21 | Py | `rma("yi", "vi", data = dat)` keeps measure for labels | measure "" (needs confirmation, inferred) | Mn | Carry measure from Escalc | S |
| D-G19, D-G20, D-G21, D-G22, D-G23 | Both | Linked NEWS; mfopt/formatters topics; user-facing index; Description lead; pointer to metafor-project.org examples | Unlinked NEWS; split pages; internals in index; 7 plain-words pages; one external pointer | Mn | Autolink NEWS; hide internals from index; lead each page with Rd Description; link the analysis examples | S |

Size totals (merged rows): about 60 S, 35 M, 8 L. Most P0 rows are S or M because the R-faithful code already exists and is only unwired.

## 3. Fix waves (parallel lanes never edit the same file)

Rule for every lane: before editing, run `tools/lane_preflight.sh` and `--file PATH`. Each lane owns the files listed and no others. A lane that needs a line in a file it does not own sends that line to the owner. CPU light: tests by file, not the full suite, until merge.

### Wave 1 (parallel; start now)

| Lane | Owns (only these files) | Gaps |
|---|---|---|
| **Py-A display** | new `src/metafor/_display.py` (attaches `__repr__`/`__str__`/`summary` to classes at import, so model files are untouched), `_print.py`, `tr_print_*.py`, `tr_r_style_printing*.py` | PS-01, PS-04, PS-06 (Py), PS-07, PS-08, PS-09, PS-13 (Py), PS-14 (Py), PS-15 (Py), PS-16, PS-18 (printer), PS-21 (Py), PS-22 (Py), M-G14, IF-09, EWM-05 |
| **Py-B dispatch and public surface** | `__init__.py`, `uni_methods.py`, `w6_glmm_methods.py` (non-print parts), `tr_rma_model_object_utilities.py`, `w2_formula.py` (rename only), `w5_matreg.py`, `tr_matreg_methods.py` | PY-confint-selmodel-wrong-dispatch and PY-predict-rma_mv-drops-transf first; then M-G01, IF-04, M-G16, PY-generic-confint-anova-rma_mv, PS-19 (Py), M-G05, M-G06 (Py), M-G17 (Py), M-G18 (Py), M-G19 (Py), M-G20 (Py), M-G22 (Py permutest), IF-03, M-G04 (Py; record call by wrapping fitters at export), PS-18 (export the R-style Matreg); adds the one `import _display` line for Py-A |
| **Py-C fitters and interface** | `rma_uni.py`, `rma_mv.py`, `rma_glmm.py`, `rma_mh*.py`, `escalc.py`, `escalc_methods.py`, `_mv_optim.py`, `w6_glmm_cm.py`, new `_warn.py`, new `_control.py` | IF-01, IF-10, IF-14, IF-16, EWM-01 (Py), EWM-03, EWM-10, EWM-13, EWM-16, BOTH-rma.ls-alpha-bounds-ignored (Py), PY-rma_mv-nearpd-ignored, BOTH-rma_mv-optimizer-control-discarded (Py), PY-rma_mv-control-key-spelling, PY-rma_glmm-control-subsets-ignored, P21; defines `MetaforWarning` in `_warn.py` |
| **Py-D plots** | `_forest.py`, `_funnel.py`, `w3_*.py` | M-G03, P01, P11, P02, P03 (Py), M-G13, P05, P04, M-G11, IF-19 (Py), M-G12, P20 (Py), P07, P08, P09, IF-11, P12 (Py; dispatch internally, no `__init__` change), M-G09, P13 (Py), M-G10 (Py ls), M-G22 (Py plots), P16, P17, P18, EWM-07, EWM-08, EWM-09 |
| **Jl-A display and result types** | new `src/port/show_r.jl`, `tr_print_*.jl`, `print_s5.jl`, `w4_bias.jl`, `w4_influence.jl`, `robust.jl` | PS-02, PS-03, PS-05, PS-06 (Jl), PS-08 (Jl), PS-10, PS-11, PS-13 (Jl), PS-14 (Jl), PS-15 (Jl, including `fsn(yi, vi)`), PS-16 (Jl), PS-17, PS-20, PS-22 (Jl), M-G02 (types), IF-06 (robust part), IF-08, EWM-11, EWM-17 (Jl) |
| **Jl-B dispatch** | `src/Metafor.jl`, `uni_methods.jl`, `tr_confint_rma_mv.jl`, `w4_profile.jl`, `selmodel.jl`, `permutest.jl`, `tr_rma_model_object_utilities.jl`, matreg files | JL-generic-confint-mv-selmodel, M-G07, PS-19 (Jl), IF-05 (confint, profile), M-G08, JL-predict-selmodel-crash, JL-predict-RmaMv-missing-kwargs, JL-predict-hetvar, M-G06 (Jl), M-G17, M-G18, M-G19, M-G20, M-G22 (Jl permutest), M-G23, IF-03, M-G04 (Jl), EWM-04, JL-btt-string-literal; adds `include("port/show_r.jl")` for Jl-A on day one |
| **Jl-C fitters and interface** | `rma_uni.jl`, `rma_mv.jl`, `rma_glmm.jl`, `escalc.jl`, `vcalc.jl`, `optim_mv.jl`, `conv.jl` | IF-02, DS-7, IF-12, IF-15, IF-17, IF-18, IF-06 (vcalc part), PS-21 (Jl kw), JL-method-fallback-list-dropped, JL-rma_mv-subset-not-ported, IF-05 (subset, slab), BOTH-rma.ls-alpha-bounds-ignored (Jl), JL-rma.ls-tau2max-wall, JL-control-no-pmatch, JL-rma_mv-tdist-kw, BOTH-rma_mv-optimizer-control-discarded (Jl), BOTH-optimizer-choice-stand-ins, EWM-01 (Jl), EWM-06, EWM-14, EWM-15, BOTH-rma.ls-link-identity-optbeta, BOTH-selmodel-optimizer-restricted (coordinate with Jl-B on `selmodel.jl`: Jl-C owns the optimizer section only after Jl-B lands) |
| **Data (both repos)** | new `src/metafor/data/`, `w6_data.py`; new `Metafor.jl-m2/data/`, `w6_datasets.jl`; `PROVENANCE.md` data sections | Waits on Shinichi's licence decision. DS-1, IF-07, D-G10, DS-13, DS-2, DS-3, DS-8, DS-9, DS-10, DS-11, DS-12, DS-16 |
| **Docs (existing site-py, site-jl, site-align lanes)** | `docs-port/**` only | D-G2 now (one line); continue D-G1; then D-G3 to D-G23, DS-5, DS-6, DS-14. Do not start a second docs agent while the Rd fix runs |

### Wave 2 (after Wave 1 Jl-A lands)

| Lane | Owns | Gaps |
|---|---|---|
| **Jl-D plots** | `forest.jl`, `funnel.jl`, `w3_*.jl`, `tr_missing_plot_methods*.jl`, `tr_Missing_plot_methods_and_plot_family_exports.jl` | M-G03 (Jl), P01 (Jl), P11 (Jl), P02 (Jl), P03 (Jl), P07 (Jl), M-G10, M-G15, M-G21, P15, M-G22 (Jl plots), P04, M-G11 (Jl), M-G12, P20 (Jl), P06, P10, P12 (Jl), IF-11 (Jl), M-G09, P13 (Jl), P14, P16 to P19 (Jl) |

Jl-D waits because the trimfill, cumul and robust plots need Jl-A's typed results. It can start on the RmaMv/RmaMh forest and funnel branches earlier, since those files are not touched by Jl-A.

### Wave 3 (one agent per repo, alone)

1. **Python warning sweep** (EWM-02): replace `warnings.warn(...)` with the `MetaforWarning` helper and `stacklevel` across all files. It touches every file, so it runs only when no other Python lane is open.
2. **Rd example harness** (DS-4, D-G6): translate every Rd `\examples` block into Python and Julia, run it, diff against captured R output, and publish the result on each reference page with figures. This needs the data lane.

## 4. Process guards so the class does not recur

Each guard names the checker that enforces it. Run all checks locally (private repos: no GitHub Actions, D-303).

1. **Parity manifest generated from R, not from our code.** A script reads the pinned `NAMESPACE` and `man/*.Rd` and writes `parity/manifest.csv`: one row per export, per `S3method(generic, class)`, per Rd argument, per Rd topic. Each row needs a status from a closed list: `works`, `works-different (reason)`, `refused (decision ID)`. An empty status fails. Checker: `tools/parity_manifest_check.{py,jl}`.
2. **Generic by class smoke matrix as a committed test.** For each `S3method(generic, class)` row, fit a fixture of that class and call the R name (`confint`, `forest`, `funnel`, `predict`, `anova`, `profile`, `plot` and the rest). It must succeed unless the manifest says `refused`. The probes that found the M-G gaps become this test. This closes the "working code under another name" failure.
3. **Print parity through the user path only.** Compare `str(obj)` / `repr(obj)` (Python) and `sprint(show, MIME"text/plain"(), obj)` (Julia) with R's captured `print()` and `summary()` output. A test that calls `render_*` or `rtext_*` directly does not count towards parity. Checker: a lint that fails when a renderer has no default-display test.
4. **No silent no-ops.** Every Rd argument that the port accepts must either change behaviour (a test shows it) or raise a `MetaforWarning` saying it was ignored. Checker: the manifest's argument rows plus a test per `accepted-ignored` row. This covers `verbose`, `digits`, `legend`, `nearpd`, `control` keys, `progbar`.
5. **Defaults must run.** A call with R's default arguments must never raise `NotImplementedInPort`. If R's default cannot be reproduced, choose a valid documented default and say so. Checker: the smoke matrix calls each function with defaults only.
6. **Warning and message parity.** Extract every `warning()`, `stop()` and `message()` string and every `mstyle$warning` / `mstyle$verbose` line from the pinned R source. Each must appear in the port (Python `True`, Julia `true` spelling) or be listed in the manifest. Run tests with warnings set to "always". Checker: `tools/message_parity_check`.
7. **Rd example harness as the definition of done.** A function is done when its Rd example block runs in both languages and its output matches R within the stated tolerance. The site shows that output and figures. Checker: the harness from Wave 3, run locally before merge.
8. **Site checker checks against R.** Add to `docs-port/check.py` and `check.jl`: every Rd topic has a page; each page lists every Rd argument, has Value, References and See Also with resolving links, and at least one example with output; plotting pages have a figure; the R link matches `^https://wviechtb.github.io/metafor/reference/[a-z0-9.\-]+\.html$`; no page contains a literal `----------`; reference index excludes internals.
9. **One interface conventions page, tested.** Index base, column-name lookup, keyword names (`cluster=`), NA handling and digits are written down once per language and tested by calling every fitter the R way (`subset=[1,2,3]`, `subset=[-1]`, column names with `data=`).
10. **An owner for the seam.** Name one lane per language as owner of the public surface (`__init__.py`, `Metafor.jl`, the generics). Every new translated function must be registered there before its lane can close. Rose's after-task check reads the manifest, not the lane's own parity report.
11. **Decisions that block users go to Shinichi within the day.** A blocker such as dataset licensing gets a decision ID and a draft answer for Shinichi, not a parked note. Checker: the manifest's `refused` rows must cite a decision ID that exists in `DECISIONS.md`.

## 5. What this ledger does not cover

- Rose did not re-run any probe. The three items marked "inferred" (EWM-10, DS-16, P21) need a run.
- Numerical agreement of model fits was not re-audited. This ledger covers the user-facing layer and the silently wrong numbers the lenses found.
- No file outside this one was edited.

## 6. Wave 1 status (Python lanes, Rose check 2026-11-28)

Sources: the Py-B, Py-C and Py-D lane reports, plus Rose's own runs through the user path on new simulated data (R 5.3-4). The Py-A report had not arrived. Its rows below come from a Rose spot check at 18:22 and may change once the lane reports. Scripts: `/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/rose_w1/` (`rose_w1.R`/`rose_w1.py` for the random sample, `pya.R`/`pya.py` for the Py-A spot check). "R-checked" means that Rose reproduced the R call and default print and compared it with R. Julia, Data and Docs lanes are not covered here.

### Random sample (10 of 54 claimed-closed IDs, seed 20261128)

| ID | Rose verdict | Evidence (user path vs R 5.3-4) |
|---|---|---|
| M-G03 | closed | `forest()` on rma.mv, rma.mh, rma.peto, rma.glmm and selmodel runs; every text label matches R. The only extra label is the x-axis title, which R draws with `mtext` and Python with `text`. |
| M-G05 | closed | On rma.glmm, coef, vcov, fitted, residuals, logLik, AIC, BIC, deviance, nobs, df_residual and fitstats match R (rtol 1e-5); `print(predict(glmm))` and `print(predict(glmm, transf=exp))` match R line by line |
| M-G09 | **partly** | regplot on rma.mv, rma.ls and selmodel matches R (xi, yi, pred). `regplot(rma_glmm(..., mods="~ xm"))` raises `AttributeError: 'RmaGlmm' object has no attribute 'xnames'` (w3_regplot.py line 128). Py-D's oracle has no regplot.glmm case. |
| M-G22 (Py plots) | closed | `funnel(ls)`, `qqnorm(ls, envelope=False)` and `regplot(ls)` match R's returned x and y |
| PS-19 (Py) | closed | `print(confint(mv))`, `print(anova(mvM))` and `print(confint(robust(mvM, cluster=cl), parm=1))` match R; coef and vcov of `robust(mv)` match |
| PY-confint-selmodel-wrong-dispatch | closed | `print(confint(sel))` (tau^2, tau, delta.2 profile CIs) matches R line by line |
| P20 (Py) | closed, with a new gap | `gosh(res, subsets=1000, progbar=True, parallel="snow")` is accepted, warns that it runs one fit at a time, and draws random subsets (mean k 7.04; R 6.98). **New gap NEW-W1-01:** `print(gosh(...))` shows the raw dict, whereas R prints "Model fits attempted/succeeded" and a summary table. It is not in the ledger, and its owner is Py-A or Py-D. |
| PY-rma_mv-control-key-spelling | closed | `control={"REMLf": False}`, the abbreviation `{"REM": False}` and `check_k_gtr_1` give R's logLik |
| EWM-16 | closed | escalc ZCOR with ri = 1 gives exactly R's one warning, and its print matches R |
| BOTH-rma.ls-alpha-bounds-ignored (Py) | closed (better than R) | Bounds are enforced, the bound warning matches R, and the one-sided-bound error matches R. With the second coefficient at its bound, R's nlminb stops at an interior point with logLik -5.796. Python reaches the constrained maximum, logLik -5.210, at the bound. Logged as ROSE-W1-1 in POSSIBLE-R-ISSUES.md. Minor: about 35 numpy RuntimeWarnings leak from `_optim.py`. |

### Per-ID status

**Py-A display** (no report; Rose spot check):
- closed (R-checked print): PS-01, M-G14, PS-04, PS-06 (Py), PS-08, PS-09, PS-13 (Py), PS-14 (Py), PS-15 (Py), PS-16 (fsn part)
- partly: PS-07. With tau^2 = 0, Python prints `tau ...: 0` where R prints `0.0000`.
- open: PS-22 (Py). `print(fitstats(res))` shows a nested dict, not R's table.
- not checked: PS-16 (permutest part), PS-18 (printer), PS-21 (Py), IF-09, EWM-05

**Py-B dispatch and public surface:**
- closed (lane claim): PY-predict-rma_mv-drops-transf, M-G01, IF-04, M-G16, PY-generic-confint-anova-rma_mv, M-G06 (Py), M-G17 (Py), M-G18 (Py), M-G19 (Py), M-G22 (Py permutest), IF-03, M-G04 (Py), PS-18 (export)
- closed (R-checked): PY-confint-selmodel-wrong-dispatch, PS-19 (Py), M-G05
- open: M-G20 (Py). It needs RmaMv accepted in `w6_util.py`, which this lane does not own.
- loose end: `MetaforWarning` is not exported (`from ._warn import MetaforWarning` is missing in `__init__.py`). `import _display` is in place.

**Py-C fitters and interface:**
- closed (lane claim): IF-10, P21, IF-14, IF-16, EWM-13, BOTH-rma_mv-optimizer-control-discarded (Py), PY-rma_glmm-control-subsets-ignored, PY-rma_mv-nearpd-ignored (raises; nearPD itself is not written)
- closed (R-checked): PY-rma_mv-control-key-spelling, EWM-16, BOTH-rma.ls-alpha-bounds-ignored (Py)
- partly:
  - EWM-01 (Py): rma, rma.mh and rma.peto print verbose output; rma.mv and rma.glmm print nothing.
  - EWM-03: rma gives R's exact warning, once per session as in R. regtest, ranktest, hettest, fsn, tes and conv.delta do not call `chkviarg` yet, because those files belong to other lanes.
- open:
  - IF-01: waits for Shinichi's decision.
  - EWM-10: stays inferred. The lane found no data on which R's saturated fit fails, so nothing could be tested.

**Py-D plots:**
- closed (lane claim): P01, P11, P02, P03 (Py), M-G13, P05, P04, M-G11, IF-19 (Py), M-G12, P07, P08, P09, IF-11, P12 (Py), P13 (Py), M-G10 (Py ls), P17, EWM-07, EWM-08, EWM-09
- closed (R-checked): M-G03, M-G22 (Py plots), P20 (Py)
- partly:
  - M-G09: rma.glmm fails, as described above.
  - P16: shade and dist work only with exp or tanh.
  - P18: graphical `...` such as `lwd=` is still refused.
- open (no Python lane assigned): P19
- loose ends:
  - `rma_mv.py` ids should be 1-based.
  - `_selmodel.py` drops `slab` after the ML refit (PYD-1). In Rose's own run, the selmodel forest labels matched R, because the fit was built from `rma(..., slab=)` passed directly.
  - Py-D's plot test gives the rma.glmm, selmodel and rma.mv fits R's estimates before comparing. That is acceptable for plot geometry, but it is not an end-to-end check.

**New gaps found by this check:**
- NEW-W1-01 (Py, Mn): `print(gosh(...))` shows the raw dict.
- NEW-W1-02 (Py, Mn): a bounded rma.ls fit leaks numpy RuntimeWarnings (`_optim.py` line 185).

**Import check:** `import metafor` works in a clean process (367 names), and `from metafor import *` works (283 public names).

## 7. Wave 1 status (Julia lanes Jl-A, Jl-B, Jl-C; Rose check 2026-11-28)

Evidence: lane reports; Totoro run `TOTORO-TESTS-20261128-1811.md` against `TOTORO-TESTS-20261128-1448.md`; a fresh precompile of `Metafor` in a scratch depot (Julia 1.13.4: no warnings, no method-overwrite messages); and a user-path spot check of 10 randomly drawn closed IDs (seed 20261128) on new simulated data (seed 777), R 5.3-4 output captured with `capture.output(print(...))`, Julia through `sprint(show, MIME"text/plain"(), obj)` and the R-named generics only. Scripts: scratchpad `rose/make_rose_w1.R`, `rose/rose_w1.jl` (not committed). Nothing was committed.

**Totoro.** No suite dropped against 1448. Julia 9594 pass / 30 fail to 15320 / 25; Python 9574 / 149 to 13056 / 128. Identical to the 1724 run. The new suites pass: `show_r` 47 + 1 broken, `dispatch_jlb` 48 + 6 broken, `r50_fitter_interface` 45. `test_dependent` no longer appears because the runner list changed (it errored in 1448). Caveat: Julia `w4_bias` still errors on Totoro (`using JSON` at `runtests_w4_bias.jl:8` without `push!(LOAD_PATH, @__DIR__)`), so Jl-A's "w4_bias 597/0" is local only.

**Spot check (R-named call, default print).** Verified exact: PS-02 (print and summary of rma.mv), PS-11, PS-13, PS-06 (k0 line, with and without filled studies), JL-predict-hetvar (rma.uni, scalar and vector), IF-18 (logical subset fit equals R; string subset gives a clear message). Numbers equal, display differs: EWM-04 (warning text equals R in AIC, BIC, fitstats; but see N2, N3), IF-06 vcalc keyword (matrix equal to 1e-12; bare matrix display is the open PS-21 label part), M-G06 (coef, vcov, logLik, AIC, BIC, sigma to 1e-10; print and confint print equal R for the same unnamed input). Partly: M-G17 (dispatch on rma.mv, rma.ls, selmodel works and grids and ll agree with R to about 2e-7, the fit's own agreement; but the default display is a `Dict` dump, see N1).

| ID | Status | Note |
|---|---|---|
| PS-02 (Jl) | closed | Rose verified |
| PS-03 | closed | lane test |
| PS-05 (Jl) | closed | lane test |
| PS-06 (Jl) | closed | Rose verified |
| PS-08 (Jl), PS-10 | closed | lane test |
| PS-11 | closed | Rose verified |
| PS-13 (Jl) | closed | Rose verified |
| PS-14 (Jl), PS-15 (Jl), PS-16 (Jl), PS-17, PS-20, PS-22 (Jl) | closed | lane test |
| M-G02 | partly | types and displays exist; not exported from `Metafor.jl` (Jl-B line pending: RResult, TrimfillRma, RobustRma, RegtestResult, RanktestResult, FsnResult, TesResult, HcResult, HettestResult, CumulRma, InflRma, SummaryRmaMv, SummarySelmodel); plots on them wait for Jl-D |
| IF-06 (robust part) | closed | lane test |
| IF-06 (vcalc part) | closed | Rose verified numbers |
| IF-08 | partly | setmfopt and IOContext digits work; `rma(...; digits=)` waits on Jl-C line `_set_fit_digits!(res, digits)` in rma_uni.jl and rma_mv.jl; see N4 before adding it |
| EWM-11, EWM-17 (Jl) | closed | lane test |
| JL-generic-confint-mv-selmodel, M-G07, IF-05 (confint, profile) | closed | lane test |
| PS-19 (Jl) | partly | predict(mv) still a NamedTuple until the rename below |
| M-G08 | partly | predict, fitted, residuals, anova, confint done; forest, funnel go to Jl-D |
| JL-predict-selmodel-crash | closed | lane test |
| JL-predict-hetvar | partly | rma.uni closed (Rose verified); rma.mv waits on the rename |
| JL-predict-RmaMv-missing-kwargs | open | code ready in tr_confint_rma_mv.jl; needs Jl-C rename in rma_mv.jl:1469 `function predict(x::RmaMv;` to `function _predict_rma_mv_core(x::RmaMv;` (not landed) |
| M-G06 (Jl) | closed | Rose verified |
| M-G17 | partly | dispatch closed (Rose verified); display open (N1) |
| M-G18 | closed | lane test |
| M-G19 | partly | `plot` methods on fits exist but are not exported |
| M-G20, M-G23 | open | in w6_util.jl, not owned by any Wave 1 lane |
| M-G22 (Jl permutest) | closed | lane test |
| IF-03, M-G04 (Jl) | open | fitters in Jl-C files must record their call |
| EWM-04 | closed | Rose verified the warning; display issues N2, N3 are new rows |
| JL-btt-string-literal | partly | anova closed; rma_uni.jl:498 `_set_btt` still `occursin(btt, n)`, Jl-C line `occursin(Regex(btt), n)` not landed |
| IF-02, DS-7, IF-12, IF-17 | closed | lane test |
| IF-15 | closed | lane test |
| IF-18 | closed | Rose verified |
| EWM-15 | closed | lane test |
| IF-05 (subset, slab), JL-rma_mv-subset-not-ported, JL-rma_mv-tdist-kw | closed | lane test |
| PS-21 | partly | `cluster=` keyword closed; printed labels open (a labelled type broke `isa Matrix{Float64}` in runtests_s3.jl:131,134; needs a decision) |
| JL-method-fallback-list-dropped, JL-control-no-pmatch, JL-rma.ls-tau2max-wall | closed | lane test |
| BOTH-rma.ls-alpha-bounds-ignored (Jl) | closed | lane test, with R's at-bound warning |
| BOTH-rma_mv-optimizer-control-discarded (Jl) | closed | warns "ignored" |
| BOTH-optimizer-choice-stand-ins (Jl) | partly | warnings done; page docs not done |
| EWM-01 (Jl) | partly | rma_uni iteration trace only; rma_mv, rma_glmm open |
| EWM-06 | open | rma_mv's R trace comes from nlminb (not available) |
| EWM-14 | closed, untested | no R case triggers it |
| BOTH-rma.ls-link-identity-optbeta | open | not started |
| BOTH-selmodel-optimizer-restricted | open | selmodel.jl belongs to Jl-B |

**New items found by this check.**

- N1 (Jl-B returns, Jl-A shows): `profile(res)` for RmaUni, RmaMv, RmaLs and selmodel returns `Dict{String,Any}`, so the REPL shows a Dict dump; R prints the `data.frame(component, ll)` table. The renderer `rtext_profile` already exists in tr_Printing_of_permutest_gosh_profile_selmodel_objects.jl and is unwired: the same class of mistake as section 1. Fix: a typed `ProfileRma` returned by w4_profile.jl and tr_confint_rma_mv.jl, with a `show` in show_r.jl.
- N2 (Jl-B, uni_methods.jl): `AIC(m1, m2)` and `BIC(m1, m2)` display a NamedTuple `(df = [...], AIC = [...])`; R prints a two-column data frame with row names.
- N3 (works-different): `fitstats(m1, m2)` labels columns "1", "2"; R uses the argument names. Julia cannot deparse arguments; accept a `names=` keyword or document it.
- N4 (risk for IF-08): `_FIT_DIGITS` in show_r.jl is a `WeakKeyDict` keyed on the `beta` array, which hashes by content, so a fit with `digits=2` would change the display of any other fit with equal coefficients. Key by object identity or store digits on the fit before Jl-C adds the line.
- N5 (Jl-A test file): add `push!(LOAD_PATH, @__DIR__)` before `using JSON` in test/port/runtests_w4_bias.jl so the suite runs on Totoro.

No R defect was found, so nothing was added to POSSIBLE-R-ISSUES.md.

**Full-suite run:** Totoro run 20261128-1854 (`TOTORO-TESTS-20261128-1854.md`), compared suite by suite with the 1448 baseline. No suite lost a passing test or gained a failure.
- Python: 72 suites, 13058 passed, 128 failed. The baseline had 64 suites, 9574 passed and 149 failed. All of the 21 fewer failures are in w4_influence (28 to 7).
- Julia: 67 suites, 15320 passed, 25 failed. The baseline had 62 suites, 9594 passed and 30 failed.
- The new user-path suites all pass: display_user_path 24 (1 skip), plots_user_path 49, pyb_dispatch 15, pyc_fitters_interface 13.
- The Julia suite `test_dependent` (0/1 at baseline) is absent from the new run, so it was renamed or removed. Its owner should confirm which.
- The sync reported one `.py`/`.jl` file that still names a Mac path.
