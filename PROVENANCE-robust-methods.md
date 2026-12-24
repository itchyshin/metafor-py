# PROVENANCE: robust group (robust and profile)

Source: R metafor 5.3-4, pinned commit 0031b3e: robust.r, robust.rma.uni.r, robust.rma.mv.r, profile.rma.uni.r,
profile.rma.mv.r, misc.func.hidden.profile.r (Copyright (C) Wolfgang Viechtbauer, GPL >= 2). For
robust(clubSandwich=TRUE), the computations metafor calls in the R package clubSandwich (as installed in the oracle
library: vcovCR.rma.uni / vcovCR.rma.mv, vcov_CR, CR0/CR1/CR1p/CR1S/CR2/CR3, get_GH, get_P_array, Satterthwaite_df,
saddlepoint_pval, coef_test, conf_int, Wald_test / Wald_testing, covariance_array, total_variance_mat, Hotelling_Tsq,
test_nested; Copyright (C) James E. Pustejovsky, GPL-3) were read from the installed package and ported line by
line. No R and no new packages are used at run time.

Files: Python src/metafor_port/robust_methods.py, profile_likelihood.py, robust.py (now dispatches to robust_methods; the old
rma.mv-only body is kept as _pilot_robust_mv); Julia src/port/w4_robust.jl (submodule W4Robust, included from
robust.jl), w4_profile.jl (submodule W4Profile, not yet included in MetaforPort.jl), robust.jl.
Oracles: planning/w4/make-w4-robust.R (192 cases), make-w4-profile.R (30 cases).

## Tolerances (default rtol 1e-10, atol 1e-12)
* robust: no override. All matched cases agree to 1e-10 in both languages, core (R's fitted quantities) and end to end.
* KNOWN MISMATCH (robust, 1 case): `M_assmod/CS/vcov=CR3`. R stops with "Could not obtain the cluster-robust
  variance-covariance matrix" because solve() of one cluster's I - H_jj reports rcond 1.25e-16 < eps (2.2e-16).
  That matrix is singular in exact arithmetic (a cluster with leverage 1); the port uses the same LAPACK check
  (dgecon on the LU factors) and gets rcond 2.9e-16 for the same matrix: a rounding-level tie. The tests check
  that the port's rcond is below 1e-15 and report the case as unmatched.
* profile.rma.uni: no override (largest relative gap 3.7e-14).
* profile.rma.mv: MV_TOL rtol 1e-5, atol 1e-7. Each grid point re-estimates the other variance components (R
  nlminb, port BFGS + Newton), and the automatic grid is set from the base fit's estimates. Measured largest
  relative gaps: grid 4.5e-7, ll 1.3e-6, ylim 1.5e-6, beta 1.4e-7, ci.lb 4.1e-6, ci.ub 4.5e-6, rho grid 9.8e-7.

## Quirks of R reproduced
* robust.rma.uni (clubSandwich=FALSE) uses x$vb in the bread, so for a test="knha" fit any s2w factor in vb
  enters the robust vcov (R sets s2w=1 only afterwards). The port also uses x.vb (case U_knha matches).
* clubSandwich: saddlepoint coef_test gives dfs = NA (length 1) and conf_test falls back to Satterthwaite with a
  warning; QMdf for an intercept-only model is c(1, dfs).
* R's uniroot() truncates f(lower), f(upper) to +-DBL_MAX before Brent's method; the saddlepoint equation has
  f(upper) = Inf. robust_methods uses its own _uniroot_r for this. NOTE for rma_uni: _optim.uniroot (Python) passes
  infinite end values unchanged, unlike R; this changes the iterates whenever f(lower) or f(upper) is infinite.
* jsonlite writes Inf as null, so the oracle encodes +-Inf as the strings "Inf" / "-Inf".

## Not ported / not covered
print.robust.rma and profile.rma.ls / profile.rma.uni.selmodel run now (not ported when this was written); sparse=TRUE meat (same values as dense, not tested); clubSandwich with R= (withR) only gives
R's error path; profile pred/blup/code1/code2/time options; plotting.

## 2026-11-30, later: t quantile

The 44 failing cases of `tests/port/test_robust_methods.py` (all in `ci.lb`, absolute gaps of 2e-12 to 5e-12 on
limits near zero) came from the t quantile: `scipy.stats.t.isf` is off by up to 1e-11 relative against R's `qt()`
(2.22813885196494 against 2.22813885198627 for p = 0.025 and 10 degrees of freedom). `_qt_upper()` and `_qt()` in
`robust_methods.py` now add three Newton steps on the t distribution function, which is accurate; the result equals
R's `qt()` to about 1e-15 for 1 to 100,000 degrees of freedom (checked against R 4.6.0). `robust.py` uses the same
helper. Suite after the change: 385 pass, 0 fail (341 and 44 before). Other modules still call scipy's quantile
directly; their limits pass at their tolerances, but a limit near zero can show the same 1e-11 effect.

## R call order for the clubSandwich branch (19 December 2026)

`robust_methods._CSR` repeats the clubSandwich 0.6.0 computations (`vcov_CR`, `CR2`, `CR3`, `bread`, `get_GH`, `get_P_array`,
`Satterthwaite_df`, the head of `Wald_testing` and the HTA / HTB / HTZ sums) in R's own call order: `%*%` left to right through the BLAS R
loads, `chol()` / `chol2inv()` / `solve()` as reference LAPACK does them (`_mvlinalg`), `eigen(symmetric = TRUE)` through LAPACK `dsyevr`,
`mean()` and `sum()` as R accumulates them, and the zeroing of residuals below 100 eps of `residuals.rma`. It is used where the package's
R-order switch is on (`_mv_optim._R_LINALG`: macOS arm64 with Accelerate by default, `METAFOR_MV_RLINALG=0` opts out) and inside
`rma_uni._r_linalg_scope()`; elsewhere the earlier class `_CS` runs unchanged.

Limit: R's `eigen()` is `dsyevr` of R's bundled reference LAPACK 3.12.1; the port calls the `dsyevr` of the LAPACK SciPy links (Accelerate
on macOS). For the matrices tried up to order 4 the two agree to the last bit; for larger ones the tridiagonal form agrees to the last bit but
the eigenvectors (`dstemr`) differ by a few 1e-15. Where the CR2 adjustment is badly conditioned this shows in the results: Hackshaw data,
`yi ~ year`, `cluster = design` (2 clusters, Satterthwaite df 1.03) differs from R by 1.1e-10 to 2.2e-10 relative in `se`, `vb`, `ci.lb`, `QM`
(R's own values for that case move by up to 3e-9 under a 1e-12 relative change of `yi` and `vi`; `tests/oracle_robust_cr2_19dec`). Every
intermediate result before that `eigen()` call equals R's to the last bit (`tests/port/test_robust_cr2_r_order.py`). Not covered: model
matrices with missing rows in `X.f` (R then takes its NaN-safe product loop for the residuals), the EDF / EDT tails of `Wald_testing`, and
the saddlepoint root search, which keep the earlier arithmetic on R-order inputs.

## anova() and predict() on a clubSandwich fit (23 December 2026)
Like R, the package now recomputes the tests and degrees of freedom at every call for a fit made by `robust(..., clubSandwich=TRUE)`, using `RobustResult.cs`: anova with `btt` runs the Wald test (`test=x$wald_test`), anova with `X` runs one linear contrast per row (`test=x$coef_test`) plus the omnibus Wald test, and predict runs one linear contrast per row of the new X (giving `ddf`, the t-based confidence and prediction intervals, and `test` becoming z or t as in R). The `ddf` stored in the fit is not reused for these. A saddlepoint `coef_test` stops predict with R's message. For fits with `weights=` (rma.uni) or `W=` (rma.mv), R's `linear_contrast` mixes up the dimensions of the 4-d H array; the port reproduces the resulting errors (p above 1) and values (p equal to 1). Test: `tests/port/test_robust_cr2_anova_predict.py` (461 live-R cases, oracle and R script in `tests/port/oracle_cr2_anova_predict_23dec/`).
