# Provenance (slice S1)

Source: R package `metafor` 5.3-4, pinned commit `0031b3e` (GPL-2.0-or-later,
Wolfgang Viechtbauer). The port as a whole is distributed as GPL-2.0-only (2026-12-02; see NOTICE): metafor's code is GPL-2.0-or-later and is combined with translations of GPL-2.0-only R packages.

Legend: **structure-copied** = formulas, branch order, argument names, defaults and
error strings follow the R source line by line; **adapted** = same maths, different
implementation because the language or dependency differs.

| Python | R origin | Status |
|---|---|---|
| `escalc.escalc` argument checks, `add`/`to`/`drop00` logic, per-measure formulas, `vtype` choices and error messages | `escalc()` in `escalc.r` | structure-copied |
| `_pick` (element-wise vtype selection) | `for (i in seq_len(k)) if (vtype[i] == ...)` loops | adapted (vectorised) |
| `_expand1`, `_replmiss`, `_wmean`, `_equal_length`, `_all_specified` | `.expand1`, `replmiss`, `.wmean`, `.equal.length`, `.all.specified` | structure-copied |
| `_cmicalc` | `cmicalc()` | structure-copied (`lgamma` -> `scipy.special.gammaln`) |
| `_fcalc` | `.Fcalc()` (gsl `hyperg_2F1`) | adapted (`scipy.special.hyp2f1`, same `g > a+b` guard) |
| `_convp2t` | `.convp2t()` | structure-copied (`qt` -> `scipy.stats.t.isf`) |
| `Inf -> NA`, `NaN -> NA`, `vi < 0 -> NA` post-processing | end of `escalc()` | structure-copied; R's NA/NaN distinction is emulated for RTET only (`_KEEP_YI`) |
| `Escalc` container | `data.frame` with class `escalc` | adapted (plain class over numpy columns; method stubs only) |
| `transf.py` | `transf.logit/ilogit/rtoz/ztor/arcsin/iarcsin` in `transf.r` | structure-copied (`qlogis`/`plogis` -> `scipy.special.logit/expit`) |
| `_rtet.rtet` | `.rtet()` | structure-copied (edge cases, two-stage fit, `chol2inv(chol(H))[1,1]`) |
| `_rtet._brent_fmin` | R `optimize()` (`Brent_fmin`, R-core `optimize.c`) | ported from R-core C source |
| `_rtet._nmmin` | R `optim(method="Nelder-Mead")` (`nmmin`, R-core `optim.c`) | ported from R-core C source |
| `_rtet._optimhess` | R `optim(hessian=TRUE)` (`optimhess`, ndeps = 1e-3) | ported from R-core C source |
| `_rtet._bvu`, `_cell_probs` | `mvtnorm::pmvnorm` (2-d path: Genz `BVU`) | ported from Genz's published algorithm; Gauss-Legendre nodes computed with numpy instead of tabulated |

Not ported in S1: `measure="GEN"`/`yi,vi,sei` input, `slab`, `subset`, `include`, `flip`,
`add.measure`, `digits`, `cutoff`, `correct` as a string for non-bias-corrected variants, and the
R measures outside the S1 list (IRR/IRD/IRSD, MP*, POMP*, SMCRH/SMCRP/SMCRPH, CLES*/AUC*, PCOR family,
ICC/R2/alpha families, HR/HD, PRZ is included but untested by the oracle).

Known deviations: the R "unusually large yi" warning is not de-duplicated per session; warnings
use Python's `warnings` module.

## S2: univariate meta-analysis (`rma_uni.py`, `uni_methods.py`, `rma_mh_peto.py`, `_optim.py`)

Source: metafor 5.3-4 (GPL-2.0-or-later), pinned commit 0031b3e: `rma.uni.r`, `rma.mh.r`, `rma.peto.r`,
`predict.rma.r`, `confint.rma.r`, `anova.rma.r`, `leave1out.rma.r`, `blup.rma.uni.r`, `ranef.rma.uni.r`,
`residuals/rstandard/rstudent/hatvalues/cooks.distance/influence.rma.uni.r`, `fitstats.rma.r`.

| Python | R origin | Status |
|---|---|---|
| `rma_uni` flow (argument checks, NA removal, estimators FE/DL/HE/HS/HSk/SJ/ML/REML/EB/PM/PMM, DLIT/SJIT loops, Fisher scoring, `se.tau2`, knha/adhoc, I2/H2, QE/QM, fit.stats, R2) | `rma.uni()` | structure-copied |
| `_optim.zeroin2`, `_optim.uniroot` | R-core `zeroin.c` (`R_zeroin2`) and `uniroot()` | ported from C/R source (needed: PM/PMM and Q-profile CIs stop at tol = eps^0.25, so iterates matter) |
| `_numderiv.hessian`, `_numderiv.genD` (`_optim.numderiv_hessian` is the old name and calls them) | `numDeriv::hessian(method="Richardson")`, `numDeriv::genD()` | translated statement by statement since 2026-11-30 (module `_numderiv.py`, see the section "numDeriv" at the end); metafor's `method.args` are passed on (r = 8 in `rma.uni` and `rma.mv`, r = 6 in `selmodel`, plus the user's `hessianCtrl`) |
| `_optim.nlminb` (location-scale optimiser) | `nlminb()` (PORT library) | translated since 2026-11-30 (module `_nlminb.py`, see the section "nlminb" at the end); `_optim.minimize_newton` (scipy BFGS, then Newton steps) remains only as the stand-in for `optimizer="optim"` and the other optimizers |
| `_model_matrix` (formula parser) | `model.matrix()` | adapted; supports numeric terms, `factor()`, `-1`/`0`, `+`, treatment-coded categoricals only |
| `predict/confint/anova/fitstats/leave1out/blup/ranef/rstandard/rstudent/hatvalues/cooks_distance/influence/dfbetas` | corresponding `*.rma` methods | structure-copied |
| `rma_mh` (OR/RR/RD), `rma_peto` | `rma.mh()`, `rma.peto()` | structure-copied; 2x2 tables built via S1 `escalc` |

`method="GENQM"` and `confint(type="genq")` use `_farebrother.py`, a port of `CompQuadForm::farebrother`
(Farebrother 1984, AS 204); tested in `tests/port/test_genqm.py` against exact chi-square, Imhof and
Monte Carlo values, and GENQM fits match the R 5.3-4 oracle (cases `m-*GENQM`).

Not ported (raise `NotImplementedInPort`): `tau2=Inf`,
`optbeta`/`randhet`, fixed `alpha`, `link="identity"`, `rma_mh` IRR/IRD, `predict(type="prob")`,
`predict` for `rma.ls`, list-valued `btt`.
(Later status, 2026-11-30: `tau2=Inf`, `link="identity"`, `optbeta`, `randhet`, `hesspack="pracma"` and R's
`optim()` methods "BFGS" and "Nelder-Mead" for location-scale models are available; see `PROVENANCE-rma-uni.md`.)

Conventions: `btt`/`att` are 1-based (as R stores them); `subset` follows R (1-based numbers, negative numbers drop studies, or a bool mask);
`level` is stored as the tail probability (0.05); `beta` is 1-D and `vb` is p x p; unnamed matrix columns
are named `X1..`; `fit_stats` is a dict `{"ML": {...}, "REML": {...}}`. Local R has metafor 5.0.1, so
`predtype="tNN"` (5.3.x only) was checked against the oracle logic, not a local run.

Tolerances: default rtol=1e-8, atol=1e-10 for all 36 other oracle checks and for the extra R 5.0.1
cross-checks (DLIT, SJIT, GENQ, fixed tau2, custom weights with knha/adhoc, r2def variants, noint, k=1,2,
saturated, sei input, confint pl/ht/wald, influence/dfbetas, conditional rstandard, predict riley/adjust,
anova refit/Wald/btt/X, leave1out, unweighted hat), all within 1e-8. Exceptions, only for the case
`ls-ablat` (location-scale model, REML): R's `nlminb` stops short of the exact optimum on a flat likelihood,
and the Richardson Hessian (r=8, step shrinks with |x|) amplifies 1-ulp libm/BLAS noise (Hessian[2,2]
1.0182290 here vs 1.0183400 in R at the identical point). R itself varies by 1.7e-4 in alpha[1] between
`optimizer="nlminb"` and `"optim"`, larger than the gap here.

| Quantity | Measured gap (rel) | Tolerance used |
|---|---|---|
| beta | 1.07e-8 (abs 2.7e-9) | rtol 3e-8 |
| alpha | 5.3e-6 (abs 2.2e-7) | rtol 2e-5, atol 1e-6 |
| se | 5.5e-8 | rtol 2e-7 |
| se.alpha | 4.4e-5 (abs 1.4e-4) | rtol 1e-4 |
| zval.alpha | 4.9e-5 | rtol 1e-4 |
| pval.alpha | 3.9e-5 | rtol 1e-4 |
| QM | 7.5e-8 | rtol 2e-7 |
| QS | 9.8e-5 | rtol 3e-4 |
| QE, ll | below 1e-14 | default |

# Provenance (slice S3: dependent effects, `vcalc`, `rma_mv`, `robust`)

Source: `metafor` 5.3-4, pinned commit `0031b3e` (GPL-2.0-or-later, Wolfgang Viechtbauer). Files:
`vcalc.r`, `rma.mv.r`, `misc.func.hidden.rma.mv.r` (`.con.vcov.UN`, `.con.vcov.UN.chol`, `.con.E`,
`.ll.rma.mv`, `.process.G.aftersub/afterrmna`, `.ddf.calc`), `predict.rma.r`, `robust.r`, `robust.rma.mv.r`.

| Python | R origin | Status |
|---|---|---|
| `vcalc.vcalc` (cluster/subgroup/obs/type/time1,2/phi/grp1,2/w1,2/rho/rvars, pd check) | `vcalc()` | structure-copied (pairwise `R_c[i,j]` formula, defaults, error strings); dense only |
| `_mv_optim.con_vcov_UN`, `con_vcov_UN_chol`, `Term.E` | `.con.vcov.UN`, `.con.vcov.UN.chol`, `.con.E` | structure-copied for CS, HCS, UN (incl. Cholesky parametrisation), ID, DIAG, AR, HAR, CAR |
| `_mv_optim.MVLik.fit / negll` | `.ll.rma.mv` (`dofit=TRUE/FALSE`) | structure-copied: same ML and REML (`REMLf=TRUE`) formulas, same parametrisation (log variances, atanh correlations, qlogis for CAR, Cholesky for UN) |
| `_mv_optim.MVLik.grad` | none (R has no gradient) | new: analytic gradient `-1/2 tr(P dM) + 1/2 (Wr)'dM(Wr)`, `dM` from a 4-point central difference of the small `E` matrix |
| `_mv_optim.MVLik.optimise` | `nlminb()` call in `rma.mv()` | translated since 2026-11-30 (module `_nlminb.py`, see the section "nlminb" at the end); the paragraph "Optimiser" below describes the stand-in used before that date |
| `rma_mv.rma_mv` setup (random-formula parsing, nested `a/b/c` terms, NA removal, level-removal rules, single-level/k=1/unused-combination fixes, initial values `total/(s+t+g)`, `QE`, tests, fit statistics) | `rma.mv()` | structure-copied |
| `rma_mv._ddf_calc` | `.ddf.calc` (`dfs` residual / contain / numeric) | structure-copied |
| `rma_mv.predict_rma_mv` | `predict.rma()` for `rma.mv` | structure-copied (`newmods`, `intercept`, `tau2.levels`, `gamma2.levels`, `adjust`, `predtype`, `newvi`, `hetvar`, `addx`; levels must match exactly, no `pmatch`) |
| `robust.robust` | `robust.rma.mv()` with `clubSandwich=FALSE` | structure-copied (CR0/CR1/Stata variants, `dfs = n - p`, t tests); the sandwich is accumulated per cluster instead of via `bldiag` |

**Optimiser (the only numerical difference from R).** R minimises `-ll` with `nlminb()` (PORT library,
not ported; `control=list(rel.tol=1e-10)` in the oracle is a tolerance on the objective). This port
minimises exactly the same function of the same transformed parameters with BFGS (scipy) and an
analytic gradient, then Newton steps with a finite-difference Hessian of the gradient
(`_optim.minimize_newton`), run to max|gradient| < 1e-13 (reported in `res.opt_res["gnorm"]`). R's
`nlminb` stops short of the exact optimum (its log-likelihood is lower, by up to 1e-11), so estimated
quantities agree to 1e-9 to 1e-7 typically and to 7e-5 at worst (listed below). At R's own parameter
values the likelihood and everything derived from it agree to <= 1e-14 (3e-11 for `kon-mods-year`,
whose intercept is ill-conditioned because `year` is ~ 2000); this is tested by
`test_likelihood_at_R_parameters_*`, which fixes `sigma2`/`tau2`/`rho` to R's estimates.

Not ported (raise `NotImplementedInPort`/`NotImplementedError`): the `R` argument, `Rscale`, `struct` in
UNR/GEN/GDIAG/SP*/PHY*, `sparse`, `vccon`, `optbeta`/`beta`/lambda penalties, `cvvc`, `nearpd`,
(later status, 2026-11-30: of these only `struct` UNR and PHY* are still missing; see `PROVENANCE-rma-mv.md`)
`vcalc(sparse/nearpd/retdat)`, matrix-valued `rho` in `vcalc` except as `(matrix, labels)`,
`robust(clubSandwich=True)` (CR2 / Satterthwaite via the `clubSandwich` R package), `robust` for
`rma.uni`, and the other `rma.mv` methods (`ranef`, `hatvalues`, `rstandard`, `confint`, `profile`,
`cooks.distance`). Extra arguments for `nlminb` (such as `rel.tol`) are accepted and ignored.
Unsorted levels of character grouping variables are sorted in Python code-point order, R uses the
locale collation (identical for the oracle data).

Conventions: as S2 (`.`->`_`, 1-based `btt`, `level` stored as tail probability, `beta` 1-d, `vb` p x p).
`sigma2`, `tau2`, `rho`, `gamma2`, `phi` are always 1-d arrays (R: scalar 0 when the component is absent).
`dfs` keeps the argument (`"residual"`/`"contain"`/number), `ddf` the p numeric df (a scalar after
`robust`). `g_levels_k` is R's `g.levels.k`; R has no field `g.nlevels.k` (the oracle holds `{}` for it),
so `g_nlevels_k` is an alias of `g_levels_k`. Data are dicts of columns (no pandas); `random`, `mods`, `yi`,
`V`, `cluster` take column names. `rvars` takes a list of column names or `"first:last"`.

Quirk kept from R: `vcalc(rvars=...)` builds the block-diagonal matrix in the order of `unique(cluster)`
(`bldiag`), so it is only right when the rows of each cluster are contiguous; the port warns when they are not.

Data: `tests/port/data/dat.konstantopoulos2011.csv`, `dat.berkey1998.csv`, `dat.assink2016.csv` were written
with `write.csv()` from the R package `metadat` (version **1.6.0**, the version installed in the oracle
library; GPL >= 2). They contain the full public data sets (56, 10 and 100 rows).

Tolerances: default rtol=1e-6, atol=1e-8 for the 13 estimated fits; rtol=1e-10 for `vcalc`; rtol <= 1e-9
(1e-8 for `kon-mods-year`) and ll to 1e-8 at R's parameters. All gaps below are R's `nlminb` noise (the
port's logLik is never lower than R's by more than 1e-10, tested); exceptions to the default are all in `berkey-UN`, `berkey-UN-ML`,
`berkey-HCS`:

| Case / quantity | Measured gap (rel) | Tolerance used |
|---|---|---|
| berkey-UN pval | 2.6e-6 | rtol 1e-5 |
| berkey-UN-ML QMp | 4.6e-6 | rtol 2e-5 |
| berkey-UN, berkey-HCS ML BIC (abs 3.1e-7 / 5.6e-7 on a value of 0.14) | 2.2e-6 / 4.0e-6 | rtol 1e-5 |
| berkey-HCS se, zval | 2.0e-6, 1.9e-6 | rtol 1e-5 |
| berkey-HCS pval | 6.9e-5 | rtol 2e-4 |
| berkey-HCS tau2 | 5.7e-6 | rtol 2e-5 |
| berkey-HCS QMp | 2.6e-5 | rtol 1e-4 |
| berkey-HCS vb | 4.1e-6 | rtol 1e-5 |
| everything else (beta, se, tau2/sigma2/rho, QE, QM, ll, fit statistics, robust, predict) | <= 1e-6 (typically 1e-8 to 1e-9) | default |

# Provenance: nlminb (PORT library routine DRMNF), added 2026-11-30

`_nlminb.py` is a line-by-line translation into pure Python of the optimization routine DRMNF (no bounds, gradient
by finite differences) and the 16 routines it calls (DRMNG, DA7SST, DPARCK, DS7GRD, DD7DOG, DL7UPD, DW7ZBF, DV7DFL
and the small DL7* and DV7* kernels), together with `Rf_divset`, the call loop of `port_nlminb` and the R wrapper
`nlminb()` (control names with partial matching, NaN to +Inf, convergence code and message strings).

Credits and sources:

- David M. Gay, PORT mathematical subroutine library, AT&T Bell Laboratories; Fortran text from netlib
  (`https://netlib.org/port/`) as shipped in R 4.6.0, `src/library/stats/src/portsrc.f`.
- Douglas Bates and Deepayan Sarkar: the R interface `nlminb()` (`src/library/stats/R/nlminb.R`).
- R Core Team: the C glue `src/library/stats/src/port.c` and `nlminb.R`.
- Reference: Gay, D. M. (1990). Usage summary for selected optimization routines. Computing Science Technical
  Report 153 (CSTR 153), AT&T Bell Laboratories, Murray Hill.

Licence status: UNRESOLVED. `COPYRIGHTS.portsrc` in the R sources says `portsrc.f` is based on netlib PORT and quotes
the netlib readme; `portsrc.f` has no licence header. The readme calls the `mnf`, `mng`, `mnh` routines and their
double-precision versions "publicly available" and states no copying or redistribution terms. The owner approved
crediting David M. Gay on 2026-11-30; the licence question itself stays open. (2026-12-02: the decision to split estmeansd out and label the package GPL-2.0-only
does not change this; the PORT routines stay as taken from R 4.6.0's own distribution, with no further claim, and
this status remains UNRESOLVED.)

Where it is used (each place R calls `nlminb()` without bounds, gradient or Hessian):

| Python | R call | Notes |
|---|---|---|
| `_optim.nlminb` | `try(suppressWarnings(nlminb(start, fn, control=optcontrol)))`, then `.chkconv()` | warnings suppressed as in R; R's error text when the convergence code is not 0 |
| `rma_uni._fit_ls` (location-scale model, log link) | `nlminb(start=alpha.init, .ll.rma.ls, ...)` | all q scale coefficients stay in the vector, as in R (a fixed one is ignored by the objective) |
| `_mv_optim.MVLik.optimise` (`optimizer="nlminb"`, the default) | `nlminb(start=c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init), .ll.rma.mv, ...)` | R's vector layout, with a single 0 for a term that is not in the model |
| `_selmodel` (`control optimizer="nlminb"`) | `nlminb(start=c(beta.init, tau2.init, delta.init), .selmodel.ll.*, ...)` | also for the tau^2 = 0 refit of the likelihood ratio test |

Optimizer control arguments (`rel.tol`, `iter.max`, `eval.max`, `x.tol`, `abs.tol`, `xf.tol`, `step.min`, `step.max`,
`sing.tol`, `trace`, ...) are passed on and act as in R. Not used: `rma_glmm` (separate module), `type="stepcon"`,
and the other optimizers, which remain stand-ins (except `optim` with method "BFGS" or "Nelder-Mead" and, for
`link="identity"`, `constrOptim`, which are translations of R's routines since 2026-11-30).

What "same as R" means here. The optimizer itself is bitwise equal to R's `nlminb()` on arm64 R 4.6.0 linked to
the reference BLAS (tested: `tests/port/test_nlminb.py`, 16 objectives with stored hexadecimal results, both
fused multiply-add paths). The model likelihoods are the same functions as in R but are evaluated with different
linear algebra, so they agree with R's to about 1e-15 relative, not bit for bit. `nlminb()` takes forward
differences of the objective, which amplify such rounding differences, so a fit can stop one iteration earlier or
later than R's. The stored R reference values of the test suites were made with R's default BLAS on the Mac that
produced them (Apple vecLib; checked 2026-11-30 by rerunning the oracle scripts with both BLAS libraries), and R with
the reference BLAS differs from those stored values by the same mechanism. Measured gaps are in
`PROVENANCE-rma-uni.md` and `PROVENANCE-rma-mv.md`.

Python below 3.13 has no `math.fma`; `_fma.py` then supplies an exact fused multiply-add (computed with
`fractions.Fraction`, rounded once), which gives identical bits (tested) at a lower speed.

## numDeriv (Richardson Hessian), 2026-11-30

`_numderiv.py` is a translation of `hessian.default()` and `genD.default()` of the R package numDeriv, version
2016.8-1.1, by Paul Gilbert and Ravi Varadhan (Copyright 2006-2011 Bank of Canada, 2012-2016 Paul Gilbert; licence
GPL-2). numDeriv is plain R code, so the translation keeps R's order of evaluation in ordinary double arithmetic: no
fused multiply-add and no NumPy reductions. Step sizes `h0 = abs(d*x) + eps*(abs(x) < zero.tol)`, r halvings, the
Richardson table with factors 4^m, the off-diagonal formula that subtracts the two diagonal terms, the extra first
function call of `hessian.default()` (its length check), and the same errors (`v` other than 2, a vector valued
function, `r = 1`). Not available: `method = "complex"`, vector valued functions in `genD`.

Licence note: numDeriv's DESCRIPTION says "GPL-2" (not "GPL (>= 2)"), so `_numderiv.py` carries
`SPDX-License-Identifier: GPL-2.0-only`. Decided 2026-12-02: the package as a whole is GPL-2.0-only (the same applies
to the `numDeriv::grad` translation in `conv.py`, now labelled GPL-2.0-only).

Where it is used (each place metafor calls `numDeriv::hessian()`):

| Python | R call | Notes |
|---|---|---|
| `rma_uni._fit_ls` | `numDeriv::hessian(func=.ll.rma.ls, x=hesspars, method.args=con$hessianCtrl, ...)` | `hesspars = c(alpha)`: all q scale coefficients, a fixed one included (R then takes `H[hest, hest]`); r = 8 unless `hessianCtrl` sets it; the other `hessianCtrl` entries (`d`, `eps`, `zero.tol`) now reach numDeriv (before, only `r` did) |
| `rma_mv` (`cvvc`) | `numDeriv::hessian(func=.ll.rma.mv, x=..., method.args=con$hessianCtrl, ...)` | r = 8 by default; `hessianCtrl` is now passed on (before, it was ignored) |
| `_selmodel` | `numDeriv::hessian(.selmodel.ll.*, x=c(beta, tau2, delta), method.args=con$hessianCtrl, ...)` | r = 6 by default; the whole `hessianCtrl` list is passed on (before, `zero.tol` was dropped) |
| `glmm_cm` | `numDeriv::hessian(.dnchg, x=res.ML$par, method.args=hessianCtrl, ...)`, r = 16 unless given, or `pracma::hessian(.dnchg, x0=res.ML$par, h=hessianCtrl$h, ...)` by `hesspack` | calls `_numderiv.hessian_by_pack` (since 2026-12-13; its own copy of the Richardson code was removed). Since 2026-12-16 (owner ruling, option B of planning/w5/cmel-sheet-16dec/SHEET.md) R's DEFAULT Hessian (no `hessianCtrl`, no `hesspack`: numDeriv r = 16, noise limited on this likelihood) is NOT copied: the ML Hessian is taken with r = 4 on the same objective integrated to 1e-10 (R: 1.2e-4); a Hessian the user asks for is computed as R computes it |

What "same as R" means here (tests: `tests/port/test_numderiv.py`, reference `tests/port/data/numderiv_r_reference.json`
made by the R script next to it):

- On 14 function and argument combinations that use only +, -, *, / and sqrt, the Hessian and the `genD` derivative
  vector are the same bits as in R, on every platform.
- R recorded every point and every function value that `numDeriv::hessian()` used inside `rma.uni(scale=)` (8 fits,
  26 to 98 function calls each). The Python code asks for the same points in the same order, bit for bit, and with
  R's function values it returns R's Hessian bit for bit. The same holds for traces made with R's reference BLAS.
- So the Hessian algorithm is not a source of difference from R. It was not before this module either: the earlier
  function in `_optim.py` gives the same bits (0 of 12,350 compared fields of `test_rma_uni` and `test_uni_methods`
  changed). What this module adds is the complete `method.args` handling, R's call with all q coefficients, R's
  error cases, and the proof by replay.
- What remains between a Python fit and R in se.alpha, va and QS is the rounding of the likelihood function. At the
  points R used, the Python likelihood agrees with R's to 5 to 26 units in the last place (0.7e-15 to 2.8e-15
  relative); R with the reference BLAS agrees with R with Apple vecLib to 1 to 5 units at the same points. With r = 8
  the smallest step is |alpha|/1280 and the second difference divides rounding errors of size 1e-15 by the square of
  that step, so the error of a Hessian entry reaches 1e-5 to 1e-3 relative for a coefficient near 0.003 to 0.01, and
  it changes with the last bits of alpha itself. With r = 4 (`hessianCtrl=list(r=4)`) the same fit agrees with R to
  3.9e-7. Measured gaps and R's own gap between its two BLAS libraries are in `PROVENANCE-rma-uni.md`.
- Closing the rest would need a likelihood that is bit for bit R's (a translation of LINPACK `dqrdc2`/`dqrsl` behind
  `qr.solve()`, of `dgemm`, `dsyrk` and `dgetrf` as compiled for R, with their fused multiply-add pattern) and it
  could then match only R linked to the reference BLAS, not the stored values, which come from Apple vecLib.

## estmeansd, metaBLUE, Rsolnp, L-BFGS-B (PYFIX17), 2026-12-01

| Module | Source (read-only) | Licence of the source | Used by |
|---|---|---|---|
| `addons/estmeansd/src/metafor_estmeansd/_estmeansd.py` (optional add-on, moved out of `src/metafor/` on 2026-12-02) | estmeansd 1.0.1 (R functions printed from the installed namespace): `qe.mean.sd`, `qe.fit`, `set.qe.fit.control`, `get.mean.sd`, `bc.mean.sd`, `mln.mean.sd`, `get.scenario`, `check_errors`, `find.lambda`, `get.location.scale.shape`, `round_lambda`, `smooth.bc.transform`, `inv.smooth.bc.transform`, `sign_pow` | GPL (>= 3) | `conv_fivenum(method="qe", "bc", "mln")` |
| `_metablue.py` | metaBLUE 1.0.0: `BLUE_s`, `Luo.mean`, `Wan.std` | GPL-2 | `conv_fivenum(method="blue")`, the add-on |
| `_solnp.py` | Rsolnp 2.0.1: `solnp`, `.subnp`, `.solnpctrl`, `.checkpars`, `.checkfun`, `.checkineq`, `.checkeq`, `.safefunx`, `.vnorm` (plain R code) | GPL-2 | `selmodel(type="stepcon")`, `selmodel(control=dict(optimizer="solnp"))` |
| `_lbfgsb.py` | R 4.6.0 `src/appl/lbfgsb.c`, the L-BFGS-B driver of `src/appl/optim.c`, `fminfn`/`fmingr` of `src/library/stats/src/optim.c` | GPL-2 or later | `metafor_estmeansd` (`qe_fit`, add-on) |
| `_nmath_gamma.py` (2026-12-13) | R 4.6.0 `src/nmath`: `qgamma.c`, `pgamma.c`, `dgamma.c`, `dpois.c` (`dpois_raw`), `bd0.c` (`ebd0` and its table), `stirlerr.c`, `lgamma.c`, `gamma.c`, `lgammacor.c`, `chebyshev.c`, `pnorm.c`, `qnorm.c`, `dnorm.c`, `cospi.c` (`sinpi`), macros of `dpq.h` | R Core Team, R Foundation, Ross Ihaka, Morten Welinder; GPL version 2 or later | `metafor_estmeansd` (`qe_fit` gamma fit, add-on) |

What is reproduced: estmeansd's control flow, including its quirks (`min(quants == 0)` replaces zeros only when all
values are 0; `con$norm.mu.bound` reaches `norm.mu.bounds` by R's partial matching, and when `lnorm.mu.bounds` is
absent the bounds are recycled from the sigma bounds; IEEE Inf/NaN start values, which L-BFGS-B projects into the
box). The Monte Carlo methods draw with R's `rnorm` (Mersenne-Twister, Inversion, exact `qnorm`; `mu + sigma * z` as
one fused multiply-add) from `r_rng`, so `seed=` gives R's numbers; R's `mean()` and `sd()` sums are kept in order.
`optimize` is the existing Brent translation (non-finite values become DBL_MAX, as R's `fcn1`), Nelder-Mead the
existing `nmmin` translation, nlminb the existing PORT translation.

Since 2026-12-13 R's `qgamma` is the translation in `_nmath_gamma.py` (bitwise against R 4.6.0 on arm64 macOS,
`tests/test_r21_fivenum_nmath.py`), and the qe fits call L-BFGS-B with Apple's vecLib `ddot` where available
(`_estmeansd.LBFGSB_BLAS`), as the R these results are compared with (`tests/test_r21_fivenum_qe.py`).
Stand-ins: SciPy `betaincinv` for R's `qbeta`; no `qbeta` accuracy warnings; unbounded
nlminb for the Weibull start value (estmeansd uses `lower = 0.001`); numpy LAPACK for `solve`/`det`/`chol` and a
least-squares solve with a dqrdc2-style rank test (tolerance 1e-7) for `qr.solve` in solnp. Measured agreement: see
the docstrings of `tests/port/test_pyfix17_fivenum.py` and `tests/port/test_pyfix17_stepcon.py`, and
COMPATIBILITY.md.

Licence: see NOTICE. DECIDED 2026-12-02 (owners: Shinichi Nakagawa, Yefeng Yang, Wolfgang Viechtbauer). The estmeansd
translation is GPL-3.0-or-later and cannot be combined with the GPL-2.0-only modules (`_numderiv.py`, `_metablue.py`,
`_solnp.py`) in one distribution. It was moved out of this package into the separate optional add-on
`metafor-estmeansd` (`addons/estmeansd`, module `metafor_estmeansd`, GPL-3.0-or-later, same code; only its imports of
`metafor` internals changed). `conv_fivenum(method="qe" | "bc" | "mln")` imports it lazily and, when it is missing,
raises an `ImportError` that names `pip install` and the folder; `"blue"` stays in the main package. The main package
is labelled GPL-2.0-only (pyproject.toml, README, NOTICE; `conv.py`, which holds the numDeriv::grad translation, is
GPL-2.0-only too). Files translated from metafor keep their GPL-2.0-or-later headers and are combined into the
GPL-2.0-only whole. The nlminb (PORT) licence status is unchanged by this decision: see the section "nlminb" above,
which stays UNRESOLVED.

## Further translations with their own licences (listed 2026-12-02; facts only, no decision)

| Module or function | Source | Licence of the source | Used by |
|---|---|---|---|
| `_alabama.py` | alabama 2025.1.0 (Ravi Varadhan): `constrOptim.nl`, `adpbar`, `auglag`, `auglag2` | GPL (>= 2) (DESCRIPTION read, R 4.4 library) | `selmodel(type="stepcon")` with optimizer "constrOptim.nl" or "auglag" |
| `_numderiv.calculus_hessian`, `tr_deltamethod_and_se_generics._fd_partial` | calculus 1.1.0 (Emanuele Guidotti): `D.num`, `hessian` | GPL-3 | `deltamethod()`, `selmodel(hesspack="calculus")` |
| `_numderiv.pracma_hessian` | pracma (Hans W. Borchers): `hessian`, `fderiv` | GPL (>= 3) | `hesspack="pracma"` in rma.uni location-scale, rma.glmm, selmodel |
| `robust_methods.py` | clubSandwich 0.6.x (James E. Pustejovsky): `vcovCR`, `coef_test`, `conf_int`, `Wald_test` | GPL-3 (per the source file; DESCRIPTION not read) | `robust(clubSandwich=True)` |
| `glmm_cm.py` | BiasedUrn (`dFNCHypergeo`) | GPL-3 | `rma_glmm` model CM.EL. UNRESOLVED whether it is a translation: the mass function is computed by exact summation, not copied; `PROVENANCE-glmm-utilities.md` says "follows the BiasedUrn C++ formulas" |

These GPL-3 translations sit inside a package labelled GPL-2.0-only. That is an OPEN owner and adviser question; it is
not resolved by the 2026-12-02 decision, which covered estmeansd only. See NOTICE and planning/overnight/LICENCE-OPTIONS.md.

## R's integrate() (QUADPACK) and `_fma.py` (listed 2026-12-02; facts only)

| Module | Source | Licence as stated in the source | Used by |
|---|---|---|---|
| `_rintegrate.py` | R 4.6.0 `src/appl/integrate.c`: `dqagie`, `dqk15i`, `dqagse`, `dqk21`, `dqelg`, `dqpsrt`; read in the R 4.6.0 source tarball | R Core Team 2001-2025, GPL version 2 or later; the file says most of it is C translation of QUADPACK routines, "part of SLATEC and therefore in the public domain". `doc/COPYRIGHTS` has no separate entry. QUADPACK's own licence text was not read (as reported in R's header) | `_selmodel.py` (selmodel likelihood integrals); `rma.glmm` CM.EL uses `scipy.integrate.quad`, not this module |
| `_fma.py` | none translated; own helper (exact fused multiply-add for Python < 3.13, `R_FUSES` for arm64 macOS builds) | SPDX GPL-2.0-or-later (own file) | `_rintegrate.py`, `_numderiv.py`, `_estmeansd` (add-on), `rma_glmm.py` and others |

## Further sources listed 2026-12-02 (round 2 check; facts only)

| Module | Source | Licence as read or reported | Used by |
|---|---|---|---|
| `_farebrother.py` | CompQuadForm 1.4.4 `farebrother` (Lafaye De Micheaux, Duchesne) | GPL (>= 2) (DESCRIPTION read) | method GENQM, `confint(type="genq")` |
| `_rtet.py` (bivariate normal, Genz BVU) | mvtnorm 1.3-7 `pmvnorm` path | GPL-2 (DESCRIPTION read, R 4.4 library; "only" in R usage). File header says GPL-2.0-or-later | tetrachoric `rtet` |
| `_glmm.py` | lme4 conventions; no lme4 code known to be translated | GPL (>= 2) as reported, not read. Translation status UNRESOLVED | `rma_glmm` UM.FS / UM.RS |
| `_rhelp.py`, `_optim.py`, `_rtet_pnorm.py`, `r_rng.py`, `_selmodel.py` (vmmin) | R 4.6.0: fround.c, pnorm.c, qnorm.c, zeroin.c, optim.c, nlm.R, RNG.c, random.c, unique.c; Brent_fmin and formatC.R as reported, not read | R Core Team, GPL version 2 or later per each header read. RNG.c also holds Matsumoto and Nishimura's Mersenne Twister (their copyright line; no licence text read) | helpers, rma.uni, tetrachoric, permutest, selmodel |

## Round 3 additions (2026-12-02; facts only; details in NOTICE)

| Module | Source (R 4.6.0 unless noted) | Licence as read | Used by |
|---|---|---|---|
| `r_sample.py` | `random.c` (sample), `sort.c` (revsort), `dbinom.c`, `bd0.c`, `stirlerr.c` | R Core Team, GPL version 2 or later | `gosh()` |
| `bias_tests.py` (`pkendall`) | `src/library/stats/src/kendall.c` | R Core Team, GPL version 2 or later | `ranktest()` |
| `tr_print_rma_mv.py` (`abbreviate`) | `src/main/character.c` (`stripchars`) | R Core Team, GPL version 2 or later | rma.mv printing |
| `tr_rma_model_object_utilities_...py` (`update.formula`, `terms.formula`) | `R/models.R`, `src/library/stats/src/model.c` | R Core Team, GPL version 2 or later | `update_rma()` |
| `r_graphics_funs.py` | `hist.R`, `density.R`, `colorstuff.R`, `character.c`; `supsmu` from `ppr.f` | R Core Team, GPL version 2 or later; `ppr.f` has no licence header (SMART package, J.H. Friedman; spline part B.D. Ripley): UNRESOLVED | plots, qqnorm envelopes |
| `_plot_utils.py` | `src/appl/pretty.c` | R Core Team, GPL version 2 or later | forest, funnel |
| `_glmm_lme4.py` | lme4 2.0-1: `src/optimizer.cpp` (Nelder_Mead), `R/deriv.R`, `R/modular.R`, `R/lmer.R`, `R/vcov.R` (as stated in the file header; lme4 source not read) | GPL (>= 2) (DESCRIPTION of lme4 2.0-1 read) | `rma_glmm` UM.FS / UM.RS |
| `_bobyqa.py` (2026-12-13) | minqa 1.2.8: `bobyqa` and `commonArgs` of `R/minqa.R` (read with body()); M. J. D. Powell's BOBYQA Fortran (BOBYQA, BOBYQB, PRELIM, TRSBOX, ALTMOV, UPDATE, RESCUE), translated from the published bobyqa.f as known to the translator (the minqa source tarball was not on the machine; fused multiply-adds read from the disassembly of the installed arm64 minqa.so) | minqa: GPL-2 (DESCRIPTION of minqa 1.2.8 read) | `_glmm_lme4._stage1_bobyqa` (not yet called by `glmer()`; see its module docstring) |
| `_uobyqa.py` (2026-12-20) | minqa 1.2.8 source (`minqa_1.2.8.tar.gz` from CRAN, sha256 5941e4b9b01978fc6d9fe24e6ca60cca66883fe9fa6ff3cbfa32aa1ac9db5467): M. J. D. Powell's UOBYQA Fortran (`src/uobyqa.f`, `uobyqb.f`, `trstep.f`, `lagmax.f`), `uobyqa` and `commonArgs` of `R/minqa.R`, `uobyqa_cpp`, `calfun`, `rval` of `src/minqa.cpp`; fused multiply-adds read from the disassembly of the installed arm64 minqa.so | minqa: GPL-2 (DESCRIPTION read; the tarball has no other licence file and the Fortran files carry no licence header); file label GPL-2.0-only | `rma_uni` location-scale fits with `control optimizer="uobyqa"` (log link, no optbeta, no randhet, two or more scale coefficients) |

