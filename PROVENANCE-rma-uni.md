# PROVENANCE-rma-uni (rma.uni gaps), R metafor 5.3-4 (pinned 0031b3ea)

Ported from `rma.uni.r`: formula engine (`formula_utils.py`: `+ - 0 1 * : I() poly() log() exp() sqrt() factor() scale()`,
treatment coding, R term labels), numeric subset, logical `btt`, `vi` scalar recycling, slab NA and duplicate naming,
measure validation, `add`/`to` vectors, `vtype` pass-through to escalc, `i2def`/`r2def` checks, location-scale models
with fixed `alpha` (NA = estimate, number = fixed; Hessian only over the free components; `parms` counts free alpha).

## R quirks reproduced (the port raises or behaves the same)
- Logical `btt` is rounded to 0/1 and then used as numeric positions (`c(F,T,T,F)` gives `btt=1`).
- `i2def` other than "1"/"2" raises "object 'vt' not found".
- `slab` with NA raises "NAs in study labels."; duplicates are made unique (`a.1`, `a.2`).
- `add`/`to` vectors: only the first element is used.
- `max(0, NaN)` is NaN; sums use sequential accumulation.

## Measured gaps (override table `_GAP_IDS` in tests/port/test_rma_uni.py)
- 27 location-scale cases (ls-*): R optimises with nlminb (PORT); the port reaches the exact optimum (gradient < 1e-13).
  R's own answer is only converged to about 1e-8 to 1e-5, and its Hessian is taken at that point. Measured maximum
  relative gaps: beta 1.2e-5 (ls-btt), se 1.5e-6, se.alpha 6.7e-4 (ls-btt, ls-scale-only), p-values 2.5e-5.
  Tolerance used for these ids only: rtol 2e-3, atol 1e-8 (p-values relative only).
- mods-ablat-x-year: QEp relative gap 1.05e-8 (limit 1e-8); same override mechanism.
- ls-alpha-fixed: p-value gap 1.1e-8.

## Not matched (8 failures)
- GENQM x3 (m-GENQM, m-mods-GENQM, m-mods2-GENQM): needed CompQuadForm::farebrother, which was not ported when this
  was written; method="GENQM" runs now (the farebrother routine is in the port).
- ls-link-identity, ls-optbeta, ls-randhet: not ported when this was written (identity link needs constrOptim; optbeta/randhet need the joint
  beta/alpha/omega2 optimisation).
- ls-norm: flat likelihood. alpha[2] port -34.9 vs R -24.2 (rel 0.445), I2 1.5e-12 vs 6.9e-8. R stops early on a flat
  ridge; no tolerance can cover it, so it stays a documented failure.
- mods-matrix: R errors because `mods` is a named list; the port accepts a dict of columns as a convenience, because
  `test_bias_tests` (another group) passes mods that way. Deliberate difference.

## Harness changes (representation only, no numerics): tests/port/oracle_common.py, test_rma_uni.py
- Numeric `subset` from the spec is converted to a mask with 1-based R semantics.
- String-valued expected entries compare as strings; `measure` is not compared when the spec gives no ai (the harness has
  no vector attributes, R reads attr(yi, "measure")).

## nlminb for location-scale models (2026-11-30)
`rma_uni(scale=)` with a log link now calls the translation of R's `nlminb()` (PORT library routine DRMNF, module
`src/metafor/_nlminb.py`; credits and licence status in `src/metafor/PROVENANCE.md`, section "nlminb"). As in R the
optimizer works on all q scale coefficients (a fixed one stays in the vector) and on the transformed scale for bounded
ones, takes finite differences, and gets the control arguments that are not rma.ls settings (`rel.tol`, `iter.max`,
`eval.max`, `x.tol`, ...). A convergence code other than 0 raises R's error "Optimizer (nlminb) did not achieve
convergence (convergence = 1).". `optimizer="optim"` and the other optimizers still use the stand-in (BFGS, then
Newton steps), and `link="identity"`, `optbeta`, `randhet` remain unavailable.

Two more changes to the location-scale code, both found through cases that R passes:
- the variance matrix of the scale coefficients is scaled back as in R (`va[!hest,] <- 0` before the transformation),
  so a fixed coefficient no longer turns the standard errors of the estimated ones into NaN;
- `_invcalc` tests for singularity relative to the size of the matrix, as R's `qr.solve()` does. With an absolute
  floor, a fit with very large tau^2 values (profile refits at extreme alpha) was reported as singular.

Measured against the stored R 5.3-4 values (arm64 macOS and x86-64 Linux, the larger gap of the two):
- The fitted values (beta, se, tau2, alpha, logLik, QM, ...) of 26 of the 30 location-scale cases that fit in both
  languages agree at the default tolerance (rtol 1e-8). The others: ls-norm (alpha 5.4e-7, see below), ls-btt
  (7.1e-5 on Linux, where the fit stops one iteration apart from R's; clean on macOS), ls-scale-2 (p-values 3.1e-8),
  ls-optimizer-optim (stand-in for optim, unchanged, 2.7e-5).
- ls-norm, the flat likelihood: alpha[2] is -24.16167612 here and -24.16168301 in R (relative 2.9e-7 on macOS,
  5.4e-7 on Linux; it was -34.9 before). Tested in tests/port/test_nlminb.py. The case itself still fails in
  test_rma_uni.py because of its Hessian-derived fields.
- Scale-part standard errors and what is computed from them (se.alpha, zval.alpha, pval.alpha, ci.lb.alpha,
  ci.ub.alpha, QS, QSp, va): gaps of 1e-8 to 1.3e-3 remain (23 cases, table `_HESS_GAP`). Cause: the numerical Hessian
  (numDeriv, r = 8) uses steps proportional to |alpha|, down to 1/128 of the first step, so the rounding noise of the
  likelihood is amplified to 1e-5 to 1e-3 relative. R shows the same: rerunning the oracle script with R's reference
  BLAS instead of the default one changes these fields by up to 2.5e-3 (ls-scale-only, ls-tau2, ls-adhoc), by 2.1e-4 in
  the ls-REML family and by 54 percent in ls-norm. The gap here is at or below R's own gap in 23 of the 30 cases.
- Before this change 28 case ids used rtol 2e-3 for every field. Now: one id keeps it (ls-optimizer-optim), ls-btt
  uses 1e-3, and the Hessian-derived fields of 23 cases use 1e-7 to 2e-3 (smallest of 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 2e-3
  that is at least 3 times the measured gap). Everything else is back at the default.

Which BLAS made the stored R values: R's default BLAS on the Mac that produced them (Apple vecLib). Rerunning
`planning/w2/make-w2-rma.R` with the default BLAS reproduces 406 of 409 stored cases in every digit (the other three
are GENQM cases whose error status depends on an installed package); with the reference BLAS only 55 of 409.

Convergence in degenerate fits. When the estimated tau^2 goes to zero (alpha to minus infinity) the likelihood is flat
and the finite-difference gradient is rounding noise, so whether nlminb ends with code 0 or with "false convergence"
or "singular convergence" depends on the last bits of the likelihood. R behaves the same way (in the exact permutation
test of a k = 6 location-scale model, 16 of 360 refits fail in R with the default BLAS and 14 with the reference BLAS,
7 of them the same; here 14 fail, 7 of them the same as in the stored run). One fit of the test suites that converges
in R stops with the convergence error here (update of a location-scale model to method="ML",
tests/port/test_tr_rma_model_object_utilities.py).

## numDeriv Hessian for location-scale models (2026-11-30)

The Hessian of the scale part is now computed by `src/metafor/_numderiv.py`, a statement by statement translation of
`numDeriv::hessian()` and `numDeriv::genD()` (numDeriv 2016.8-1.1, Paul Gilbert and Ravi Varadhan), called as R calls
it: `x = c(alpha)` with all q coefficients (a fixed one included, R then takes `H[hest, hest]`), `method.args =
con$hessianCtrl` with r = 8 unless the user sets it. New: the other `hessianCtrl` entries (`d`, `eps`, `zero.tol`) now
reach numDeriv; before, only `r` did. Tests: tests/port/test_numderiv.py (63 tests).

What was measured (R 4.6.0, metafor 5.3-4, numDeriv 2016.8-1.1; arm64 macOS and x86-64 Linux):

- The algorithm is not a source of difference. R recorded every point and function value that numDeriv used in 8
  location-scale fits; the Python code asks for the same points (same bits, same order) and, given R's values, returns
  R's Hessian bit for bit. This holds for R with its default BLAS and for R with the reference BLAS.
- Replacing the earlier function changed no number: 0 of 12,350 compared fields of test_rma_uni and test_uni_methods
  moved, and the failure counts are the same (test_rma_uni 5, test_print_rma 29, full suite on Linux 112 before and
  after, with 63 new passing tests).
- The remaining gaps in se.alpha, va and QS come from the likelihood, not from the Hessian code. At R's own points the
  Python likelihood agrees with R's to at most 2.8e-15 relative (5 to 26 units in the last place); R with the reference
  BLAS agrees with R with Apple vecLib to 1 to 5 units. With r = 8 the smallest step is |alpha|/1280, and a second
  difference divides those rounding errors by the square of the step. With `hessianCtrl=list(r=4)` the same fit
  agrees with R to 3.9e-7 (macOS) and 4.6e-7 (Linux) in se.alpha, against 4.8e-5 and 2.7e-5 with r = 8.
- R against itself (stored values from the default BLAS, Apple vecLib, against a rerun with the reference BLAS), largest
  relative gap over se.alpha, va and QS, next to the gap of this package against the stored values (macOS, Linux):

  | case family | R vecLib against R reference BLAS | Python, macOS | Python, Linux | tolerance in force |
  |---|--:|--:|--:|--:|
  | ls-norm | 5.4e-1 | 1.4 | 3.0e-1 | default (the case fails) |
  | ls-scale-only, ls-adhoc, ls-tau2, ls-optimizer-nlminb | 2.5e-3 | 8.7e-4 | 1.3e-3 | 2e-3 |
  | ls-btt | 9.0e-4 | 2.1e-4 | 7.1e-4 | 2e-3 |
  | ls-REML, ls-knha, ls-t, ls-level, ls-weights, ls-weighted-F, ls-beta-fixed, ls-intercept-F-mods | 2.1e-4 | 9.7e-5 | 5.5e-5 | 1e-3 |
  | ls-na | 9.1e-6 | 3.2e-6 | | 1e-4 |
  | ls-scale-2 | 3.7e-6 | 1.1e-6 | | 1e-5 |

  On macOS the gap of this package is at or below R's own gap in 21 of the 27 location-scale cases that have these
  fields. The 6 others: ls-norm, ls-optimizer-optim (stand-in for optim, 3.8e-5), ls-hesspack-pracma (1.0e-6) and
  three cases with gaps below 2e-8 (ls-subset, ls-intercept-F, ls-alpha-fixed).
- The 29 failing tests of test_print_rma are prints of four fits (ls_REML 10, ls_scale_only 9, ls_knha 8, ls_ML 2)
  that show these digits. R with the reference BLAS, run through the same oracle script, differs from the stored
  text in 33 of the 520 prints: the same 29 and 4 more. So these 29 cannot pass with an exact text comparison unless
  the likelihood and the BLAS arithmetic of the reference machine are reproduced bit for bit.
- Honest tolerances for a gate against the stored values: not below R's own gap. That is 2.5e-3 for the ls-scale-only
  family (the gate in force is 2e-3 and holds on macOS at 8.7e-4 and on Linux at 1.3e-3; the methods test
  `predict-ls-scale-only-ns` fails on Linux at 2.6e-3 against 2e-3), 2.1e-4 for the ls-REML family (1e-3 in force) and
  no meaningful gate for ls-norm, where R's two results differ by 54 percent. No tolerance was changed in this step:
  none could be tightened (no gap moved) and none was loosened.
- Not done: `hesspack="pracma"` and `"calculus"` are still computed with the numDeriv method (case ls-hesspack-pracma:
  gap 1.0e-6 on macOS and 4.4e-4 on Linux against R's pracma result).

## 2026-11-30, later: tau2 = Inf, identity link, optbeta, randhet, pracma Hessian, optim()

Source read: `rma.uni.r`, `misc.func.hidden.rma.ls.r` (`.ll.rma.ls`), `misc.func.hidden.r` (`.chkopt`, `.chkconv`),
`predict.rma.ls.r`; base R `constrOptim()` (R code) and `optim()` (`src/appl/optim.c`, `nmmin` and `vmmin`, already
translated for `selmodel`); `pracma::hessian()` and `pracma::fderiv()` (R code, GPL-3 or later, Hans W. Borchers);
R's `integrate()` is QUADPACK `dqagi`, for which `scipy.integrate.quad` calls the same Fortran routine.

| Item | What was done | Agreement with R 5.3-4 (arm64 macOS) |
|---|---|---|
| `tau2=Inf` | estimates from the unweighted regression, infinite variances, QM = 0, as in R | exact, printed text included |
| `link="identity"` | R's `constrOptim()` (logarithmic barrier around Nelder-Mead) with `ui = cbind(X0, Z)`, R's starting values and messages | parameters to 1e-15 in the cases checked; tau2 near the boundary to 5e-12 absolute |
| `optbeta=TRUE`, `beta=` | `nlminb()` over c(beta, alpha); variances from the numerical Hessian over all parameters | estimates 2e-7; Hessian-derived fields 9e-5 |
| `randhet=TRUE`, `omega2=` | likelihood by `integrate()` per study (same quadrature, same bits in the values checked), ML only | omega2 fixed: estimates 2e-8, Hessian-derived fields 2e-6; omega2 estimated: see below |
| `control hesspack="pracma"` | translation of `pracma::hessian()`; before, numDeriv was used whatever the setting | 4e-7 (case `ls-hesspack-pracma`, tolerance 2e-3 before, 1e-5 now) |
| `control optimizer="optim"` (`"BFGS"`, `"Nelder-Mead"`) | R's `optim()` routines in place of the stand-in | alpha 3e-10 (case `ls-optimizer-optim`, 2.7e-5 before) |

Tests: `tests/port/test_ls_options.py` (34 R cases and 11 method calls), `tests/port/test_hesspack.py`, and the cases
`ls-link-identity`, `ls-optbeta`, `ls-randhet` of `tests/port/test_rma_uni.py`, which now pass.

Not done: `randhet` with `control htransf=TRUE`; the optimizers `solnp`, `nloptr`, `constrOptim.nl` and `auglag` for
the identity link; `optim()` control `fnscale` and `parscale`; `hesspack="calculus"` (reported with R's message for a
package that is not installed).

Two places where R 5.3-4 stops and a result is returned here: `tau2=Inf` with one coefficient, and `randhet=TRUE` on a
model without a scale part (both in `POSSIBLE-R-ISSUES.md` of the planning folder).

`randhet` with omega2 estimated is rounding luck in R as well. With one estimate per study omega2 is hardly
identified: in the BCG data and in a simulated data set with a true omega2 of 0.6 R's estimate ends between 2e-7 and
2e-5. There the integrals are only accurate to 1e-4, and the last bits of the likelihood decide where nlminb stops and
whether it ends with code 0 or with false convergence. Of five such fits, three end exactly as in R on arm64 macOS,
one ends at the same boundary with a slightly different omega2, and one ends with R's convergence error after the
same 37 iterations; on x86-64 Linux more of them end with the error. The test
`test_randhet_with_omega2_estimated` accepts these three outcomes; the fits with a fixed omega2 are well defined and
are compared at the ordinary tolerances.
