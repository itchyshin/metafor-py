# PROVENANCE: rma_mv() dependent models

Oracle: planning/w5/oracle-w5-mv.json (real R, metafor 5.3.4; 112 cases). Test: tests/port/test_rma_mv_fit.py (8 test functions
covering all cases). Output for the Julia comparison: planning/w5/out-py-mv.json.

## Copied vs adapted (from R 5.3-4, pinned 0031b3e)
- Adapted line by line: `.process.G.aftersub/.afterrmna` (SP*, GEN, GDIAG, dist matrix, rho initial value = 25% quantile of
  distances), `.con.E` (log-range transform for SP*, vctransf=FALSE / vccov mode), `.con.vcov.UN(vccov=)`, the `R`/`Rscale`
  checks and rescaling, Hessian block selection and reordering for `cvvc`, `random = ~ x || g` (GEN to GDIAG), the
  'struct disregarded' and 'R names not in random' warnings.
- Reused: numDeriv Richardson Hessian (`_numderiv.hessian`, a translation of numDeriv by Paul Gilbert and Ravi Varadhan; r=8 by default, `control hessianCtrl` is passed on as R's `method.args` since 2026-11-30; before, it was ignored).
- `sparse=TRUE` is accepted and computed with dense algebra (results identical; `res.sparse` records the request).

## Results (actual counts)
- Likelihood layer (components fixed at R's values), 96 fixable cases: 96 pass at rtol 1e-8 (one override: two-UN-HCS QM, 3.7e-7).
- Full fits, 101 cases without an R error: 99 compared and pass with overrides (80 non-optimiser + 19 optimiser); 2 unmatched (two-UN-HCS, sp-SPGAU) listed below.
- R-error cases: 11 in the oracle. 2 matched by an error (err-struct-bad, err-dfs-len); 7 skipped (R package not installed:
  hjk, nmk, mads, lbfgsb3c, BBoptim, Rcgmin, Rvmmin); 2 are R-optimiser failures, not matched (below).
- Tolerance overrides: 163 (case, quantity) entries (162 full-fit, 1 likelihood-layer) in tests/port/data/rma_mv_tol_overrides.json, generated from measured gaps (key:
  layer|case|quantity, with measured abs/rel gap, tolerance = 1.5 x measured rel). Cause in nearly all: R's optimiser stops short
  (rel gaps 1e-6 to 1e-5; the likelihood layer agrees to 1e-8). Largest: berkey-UN-nlminb-rel6 (rel.tol=1e-6 in R), kon-opt-nloptr
  (R ll 1.2e-5 below the optimum), berkey-UN-opt-optim/BFGS (R finite-difference gradient, ~1e-4 in QM), sp-SPLIN-NM.
  cvvc vvc matrices match R at the default tolerance (Hessian at slightly different estimates still agrees to 1e-6).

## Not matched (findings)
1. two-UN-HCS: M is nearly singular at R's solution (min eigenvalue 1e-9; HCS phi=-0.545 makes H indefinite). R stops at
   ll=-154.805435; the exact optimiser in this port runs to a numerically singular M (ll=+112, beta 0.3155 vs R 0.3436). Other
   quasi-Newton starts (L-BFGS-B) end at ll=-158.36. The likelihood itself matches R at R's parameters (ll to 1e-8).
2. sp-SPGAU: R stops on the range->0 plateau (ll=0.564276, rho=0.132); the port's multi-start finds ll=0.624824 (rho=0.675). Port
   addition: for SP* structures the optimiser also starts from range x0.1, x0.3, x3 and keeps the best (R does not); this fixes
   sp-SPEXP (single start from R's initial value stays on the plateau, ll 0.5643 vs R's 0.5814) but makes SPGAU differ from R.
3. sp-SPLIN: R's nlminb fails to converge (error). The port returns a fit (ll=0.665735, rho=1.1976) after a Nelder-Mead finish
   (non-smooth likelihood). Not matched by an error. sp-SPLIN-NM (R Nelder-Mead) matches (rel gaps <= 1.3e-5).
4. kon-opt-ucminf: R error (convergence 4); the port raised NotImplementedInPort when this was written (ucminf is ported now and runs).

## Optimisers (control$optimizer)
**State on 22 December 2026.** Translated from the original routines: nlminb (`_nlminb.py`, the PORT routine; the default), nlm (`_nlm.py`),
ucminf (`_ucminf.py`), the BOBYQA of nloptr (`_nlopt.py`), and Nelder-Mead and BFGS (`_selmodel.py`) and L-BFGS-B (`_lbfgsb.py`) of optim. Still stand-ins from
scipy: uobyqa, newuoa, bobyqa, subplex and optimParallel. The rest of this section describes the first version and is kept as history.

First version: none was a bit-for-bit port of R's routine. Reproduced by algorithm family only (scipy, analytic gradient): optim Nelder-Mead,
BFGS, CG, L-BFGS-B (scipy NM/BFGS/CG/L-BFGS-B); nlm and uobyqa/newuoa/bobyqa/nloptr/subplex are STAND-INS (scipy BFGS, COBYQA, COBYQA,
COBYQA, Nelder-Mead). nlminb (the default) = BFGS + Newton polishing to the exact optimum (not PORT). All 19 oracle optimiser cases
(R-successful) reach the same optimum: loglik within 1e-6 (nloptr: 2e-5, R stops short), estimates within 1e-4 (rel.tol=1e-6
case: 2e-4). Not ported: lbfgsb3c, BBoptim, Rcgmin, Rvmmin, SANN, Brent (they raise NotImplementedError); hjk, nmk, mads, ucminf and optimParallel run now.

## NOT covered
print()/summary() text for rma.mv (lead's optional print oracle: not done); `vccon`, `optbeta`/`beta`/`lambda`, `UNR`, PHY*
structures, great-circle `dist="gcd"`, character inner variables with SP*; predict() for GEN/GDIAG; hatvalues/ranef & co.
`R` matrices without dimension names are assumed to be in the sorted levels of the variable (or pass (matrix, names) tuples).
## Edited outside owned files
tests/port/test_s3_oracle.py: test_unsupported_options_raise updated (R, sparse, cvvc, GEN are now supported; it now checks
optbeta, vccon and an unported optimizer still raise NotImplementedError). Pilot S3 otherwise unchanged: 30 pass, 0 fail.

## Gap closure round (2026-11-28)
- sp-SPGAU: closed. R stops at a genuine local mode (rho 0.1323, ll 0.564276); a higher mode exists (rho 0.675, ll 0.624824), so R's likelihood is the LOWER one. Cause was the port's spatial multi-start. Now the first fit follows a step-capped BFGS path (`_bfgs_capped`, port of the Julia `_bfgs_tr`), and restarts from other ranges run only when that fit sits on the flat plateau (objective unchanged when the range shrinks by e^-5). Reproduces R for sp-SPGAU, SPEXP, SPEXP-2groups, SPSPH, SPRAT, SPLIN-NM. Heuristic, not R's path: nlminb is still not ported.
- sp-SPLIN: R fails (nlminb convergence = 1) at a kink of the linear structure. nlminb now raises "did not achieve convergence" when the gradient does not vanish, as R does (previously a simplex fallback returned a fit). Matches R by error.
- two-UN-HCS: not a closable gap. phi = -0.545 is below the positive-definite bound -1/(3-1) = -0.5 of a 3-level CS correlation, so R's M is nearly singular (cond 2.2e9) and R's point is not stationary: along the directions that keep M positive definite the REML ll still rises (+1e-4 per 1e-4 step in tau2). The likelihood is unbounded toward singular M (the old Python fit reached ll +112); R stops where its Cholesky fails. The port now raises a convergence error. The fixed-component QM differs by 3.6e-7 because R's own QM is the less accurate: in 200-bit arithmetic on the same M, the port is within 1.6e-8 of the exact value and R within 3.5e-7.
- time-CS: no gap (matches R at the default tolerance in both languages, no override).

## nlminb (2026-11-30)
- `optimizer="nlminb"` (the default) is now the translation of R's `nlminb()` (PORT library routine DRMNF, module
  `src/metafor/_nlminb.py`; credits and licence status in `src/metafor/PROVENANCE.md`, section "nlminb"). It gets R's
  starting vector `c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init)` (a single 0 for a term that is not in the
  model, fixed components left in), the optimizer control arguments (`rel.tol`, `iter.max`, `eval.max`, `x.tol`, ...)
  and R's convergence check with R's error text. The step-capped BFGS path, the restarts for spatial structures and
  the Nelder-Mead finish are removed; the other optimizers are unchanged stand-ins.
- Strict comparison (86 cases that fit in R with nlminb, every quantity within rtol 1e-6 or atol 1e-8 of the stored R
  5.3-4 value, overrides ignored): 67 clean before, 81 on arm64 macOS and 82 on x86-64 Linux now. Not clean: time-UN
  (rho 1.3e-4 on macOS, 2.8e-5 on Linux), time-UN-mods (9.1e-6), sp-SPGAU (rho 9.6e-5 and 7.7e-6), sp-SPEXP-2groups
  (rho 5.0e-6), two-UN-HCS (singular ridge, see below).
- Cause of what remains: the likelihood is the same function as R's but agrees with it only to about 1e-15 relative
  (measured at R's own parameter values), and nlminb's forward differences amplify that, so a fit can stop one
  iteration before or after R's (time-UN on macOS: 58 iterations here, 59 in R; sp-SPGAU: 30 and 31; same path up to
  that point, checked with trace=1). R is not reproducible at that level either: R with the reference BLAS instead of
  its default BLAS, put through the same strict comparison against the stored values, is clean in 78 of the 86 cases
  (time-UN-mods 2.5e-5, sp-SPGAU and sp-SPEXP-2groups 4.6e-6, three kon cases 2.8e-6, time-UN 1.1e-6, and a
  convergence error for two-UN-HCS).
- Tolerance file `tests/port/data/rma_mv_tol_overrides.json`: 163 entries before, 102 now. 65 removed (all entries of
  15 nlminb cases: R-mods, berkey-HAR, berkey-HCS, berkey-UN and its cvvc, init, nochol, opt-nlminb and nlminb-rel6
  variants, time-AR, time-DIAG, time-HAR-mods, time-HCS-fix, two-CS-DIAG), 90 unchanged (cases with the other
  optimizers and the likelihood layer), 1 tightened. Wider than before, because the measured gap grew: time-UN
  G and rho 1e-4 to 2e-4, QM 3e-6 to 1e-5, se and zval 2e-6 to 5e-6, tau2 4e-6 to 7e-6, new ci.lb 2e-6 and vb 9e-6;
  time-UN-mods tau2 3e-6 to 4e-6; new sp-SPGAU rho 1e-4. One new entry belongs to a stand-in optimizer on Linux
  (berkey-UN-opt-bobyqa, fit.ML.BIC 2e-6) and is not read by any test.
- berkey-UN-nlminb-rel6: `rel.tol=1e-6` is honoured, the case passes the full-fit comparison at the default
  tolerance, and its estimate override (2e-4) is removed. The optimiser cases that use nlminb are now also compared
  as full fits.
- sp-SPLIN: R's convergence error is reproduced by the optimizer itself. two-UN-HCS stays unmatched: R with its
  default BLAS stops at ll = -154.8054, R with the reference BLAS stops with the convergence error.
- Which BLAS made the stored R values: R's default BLAS on the Mac that produced them (Apple vecLib). Rerunning
  `planning/w5/make-w5-mv.R` with the default BLAS reproduces all 112 stored cases in every digit; with the reference
  BLAS 13 of 112.
- Degenerate fits (variance components at zero): the likelihood is flat and the convergence code of nlminb depends on
  rounding, in R as well. One such fit of the test suites (three studies, `random = ~ 1 | cl/es`, both components at
  zero, tests/port/test_integ_r534.py) ends with "singular convergence" on arm64 macOS and converges on x86-64 Linux
  and in R.
- Since 2026-11-30 (owner's decision, COMPATIBILITY.md, "Deliberate differences from R"): singular (7) or false (8)
  convergence of nlminb in `rma_mv` no longer stops the fit. The fit is rerun with the BFGS + Newton optimizer from
  the starting values and a warning says that R may stop with an error in this situation (R errors on 4 of the 60 test seeds, this package warns on 3, overlap 1; COMPATIBILITY.md). Other nlminb failures are errors as before.
- Round 2 (2026-11-30): a BFGS line search that ends with "precision loss" in `_mv_optim.py` is restarted up to five times and accepted when the restart no longer lowers the function (R's `optim` rule). A pandas data frame passed in `R=` is now read by its row labels, so a data frame without matching row labels is an error, as R requires names on `R` (before, it was read in level order).
  Test: `tests/test_rma_mv_nlminb_fallback.py`.

## 2026-11-30, later: vccon, beta, optbeta, lambda1/lambda2, nearpd, gcd, character inner variables, predict for GEN, optim()

Source read: `rma.mv.r`, `misc.func.hidden.rma.mv.r` (`.ll.rma.mv`, `.con.E`, `.chkvccon`, `.process.G.aftersub`),
`predict.rma.r`; `Matrix::nearPD()` (R code, GPL-2 or later, Matrix authors; algorithm of Higham 2002);
`sp::spDists(longlat=TRUE)` (`sp_gcdist()` in `sp/src/gcdist.c`, GPL-2 or later, Pebesma and Bivand; the formula of
Meeus, Astronomical Algorithms); base R `optim()` (`nmmin`, `vmmin`).

| Item | What was done | Agreement with R 5.3-4 (arm64 macOS) |
|---|---|---|
| `vccon` | components with the same id are set to their mean inside the likelihood, then `.con.E()` again, as in R | 1e-6 or better |
| `beta` | fixed coefficients replace the estimates in the likelihood; their variances are NA | 1e-6; 3.4e-5 in a badly scaled case |
| `optbeta` | `nlminb()` over c(beta, variance parameters); variances from the Hessian over R's whole vector | estimates 1e-6; standard errors within 2e-3 |
| `lambda1`, `lambda2` | penalty added to the residual sum of squares (not on the intercept) | 6.4e-6 (flat optimum) |
| `control nearpd=TRUE` | translation of `Matrix::nearPD()` on the UN / GEN matrix and on the marginal matrix | 1e-6 |
| `dist="gcd"` | translation of `sp_gcdist()` | distances 1e-15; fits 1e-5 |
| character inner variable in SP* | indicator columns as `model.matrix(~ inner - 1)` | 1e-5 |
| `predict()` for GEN / GDIAG | values as for a model without an inner factor; no prediction interval, as in R | 1e-6, printed text equal |
| `control optimizer="optim"` (`"BFGS"`, `"Nelder-Mead"`) | R's routines on R's parameter vector in place of scipy stand-ins | 1e-11 to 1e-15 (1e-4 before) |
| starting values | "No missing values allowed in '...'" and the length checks of R | message texts equal |

Tests: `tests/port/test_mv_options.py` (29 R cases), `tests/port/test_mv_structs.py`.

The count of parameters (`parms`, used by AIC, BIC, AICc) differs from R 5.3-4 on purpose when `vccon` is given, and
`p` keeps the full number of coefficients when `beta` fixes some of them; both are described in
`POSSIBLE-R-ISSUES.md` of the planning folder.

Not done: `vccon`, `optbeta`, the penalties and `nearpd` with an optimizer other than nlminb (and, without `optbeta`,
optim "BFGS" / "Nelder-Mead"); struct "UNR" and PHY*; sparse matrices (dense arrays are used); `optim()` control
`fnscale` and `parscale`.
