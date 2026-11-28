# PROVENANCE W5 (Python): rma_mv() dependent models

Oracle: planning/w5/oracle-w5-mv.json (real R, metafor 5.3.4; 112 cases). Test: tests/port/test_w5_mv.py (8 test functions
covering all cases). Output for the Julia comparison: planning/w5/out-py-mv.json.

## Copied vs adapted (from R 5.3-4, pinned 0031b3e)
- Adapted line by line: `.process.G.aftersub/.afterrmna` (SP*, GEN, GDIAG, dist matrix, rho initial value = 25% quantile of
  distances), `.con.E` (log-range transform for SP*, vctransf=FALSE / vccov mode), `.con.vcov.UN(vccov=)`, the `R`/`Rscale`
  checks and rescaling, Hessian block selection and reordering for `cvvc`, `random = ~ x || g` (GEN to GDIAG), the
  'struct disregarded' and 'R names not in random' warnings.
- Reused: numDeriv Richardson Hessian (`_optim.numderiv_hessian`, r=8).
- `sparse=TRUE` is accepted and computed with dense algebra (results identical; `res.sparse` records the request).

## Results (actual counts)
- Likelihood layer (components fixed at R's values), 96 fixable cases: 96 pass at rtol 1e-8 (one override: two-UN-HCS QM, 3.7e-7).
- Full fits, 101 cases without an R error: 99 compared and pass with overrides (80 non-optimiser + 19 optimiser); 2 unmatched (two-UN-HCS, sp-SPGAU) listed below.
- R-error cases: 11 in the oracle. 2 matched by an error (err-struct-bad, err-dfs-len); 7 skipped (R package not installed:
  hjk, nmk, mads, lbfgsb3c, BBoptim, Rcgmin, Rvmmin); 2 are R-optimiser failures, not matched (below).
- Tolerance overrides: 163 (case, quantity) entries (162 full-fit, 1 likelihood-layer) in tests/port/data/w5_mv_tol_overrides.json, generated from measured gaps (key:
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
4. kon-opt-ucminf: R error (convergence 4); the port raises NotImplementedInPort (optimizer not ported), for a different reason.

## Optimisers (control$optimizer)
None is a bit-for-bit port of R's routine. Reproduced by algorithm family only (scipy, analytic gradient): optim Nelder-Mead,
BFGS, CG, L-BFGS-B (scipy NM/BFGS/CG/L-BFGS-B); nlm and uobyqa/newuoa/bobyqa/nloptr/subplex are STAND-INS (scipy BFGS, COBYQA, COBYQA,
COBYQA, Nelder-Mead). nlminb (the default) = BFGS + Newton polishing to the exact optimum (not PORT). All 19 oracle optimiser cases
(R-successful) reach the same optimum: loglik within 1e-6 (nloptr: 2e-5, R stops short), estimates within 1e-4 (rel.tol=1e-6
case: 2e-4). Not ported: hjk, nmk, mads, ucminf, lbfgsb3c, BBoptim, Rcgmin, Rvmmin, SANN, Brent, optimParallel.

## NOT covered
print()/summary() text for rma.mv (lead's optional print oracle: not done); `vccon`, `optbeta`/`beta`/`lambda`, `UNR`, PHY*
structures, great-circle `dist="gcd"`, character inner variables with SP*; predict() for GEN/GDIAG; hatvalues/ranef & co.
`R` matrices without dimension names are assumed to be in the sorted levels of the variable (or pass (matrix, names) tuples).
## Edited outside owned files
tests/port/test_s3_oracle.py: test_unsupported_options_raise updated (R, sparse, cvvc, GEN are now supported; it now checks
optbeta, vccon and an unported optimizer still raise NotImplementedError). Pilot S3 otherwise unchanged: 30 pass, 0 fail.
