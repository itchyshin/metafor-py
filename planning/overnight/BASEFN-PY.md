# R base/stats functions in metafor: Python port versus well-known packages

Date: 2026-11-28. Scope: audit of `src/metafor` against pinned R metafor source
(commit 0031b3e) and `docs-port/base-functions.json` (51 rows). The audit itself changed nothing in `src/`;
the code changes made afterwards are listed in "Code changes (integrator pass, 2026-11-28 evening)" at the end.

## Evidence

R oracle: R with metafor 5.3-4 library first on `.libPaths()`. Python: repo venv
(numpy 2.5.5, scipy 1.18.1, pandas 3.1.1, patsy 1.0.3; **statsmodels and formulaic are not installed**).
Test data: `set.seed(1); x <- round(rnorm(23),3); y <- round(x + rnorm(23),3)`.
Scripts: scratchpad `bf.R`, `bf.py` (not in repo).

| Check | R | Package call | Port helper |
|---|---|---|---|
| `quantile(x, c(.025,.25,.5,.975))` | -1.45655, -0.175, 0.39, 1.54935 | `np.quantile` (linear): identical | `_quantile7`: identical |
| `binom.test(7,20)`, `(13,27)`, `(3,11,p=.4)` p | 0.263175964355, 1, 0.54278612992000019 | `scipy.stats.binomtest`: identical to ~1e-16 | `_binom_test_two`: identical |
| `cor.test(kendall)` exact p | 1.0171605248965e-4 | `kendalltau` (auto=exact here): rel. diff 5e-13 | `_kendall_test`: rel. diff 6e-13 |
| `cor.test(kendall, exact=FALSE)` p | 1.96188596220944e-4 | `kendalltau(method="asymptotic")`: identical | identical |
| `weighted.mean(x, w)` | 0.28492722294695633 | `np.average(x, weights=w)`: identical | inline `sum(w*y)/sum(w)` |
| `lm(y ~ 0 + X)` NA coefs, X=[1,x,2x,y,x+y] | columns 3, 5 | `np.linalg.matrix_rank` gives rank 3 only, not which columns | `_lm_coef_na`: 3, 5 |
| same, X=[x,y,1,x+y] | column 4 | as above | `_lm_coef_na`: 4 |
| `density(x)` bw, y[1,100,256,512] | 0.3503195638579, 5.51656e-4, 0.0478488, 0.2905200, 8.20270e-4 | `scipy.stats.gaussian_kde` (same bw): rel. diff up to 3e-3 | `r_density`: rel. diff ~1e-15 |

## Table

Rows already "confirmed" in `base-functions.json` (distributions via `scipy.stats`/`scipy.special`,
`solve`, `chol`, `outer`, `kronecker`, `diag`, `slogdet`, `eigen`, `cumsum`, `pmin/pmax`, `rowSums`,
`ifelse`, `which*`, `unique/match`, `rbind/cbind`, `rep`, `seq_len`, `lgamma`, `integrate` via `quad`)
already use the standard numpy/scipy call; action **confirm**, not repeated below.

| R function | Where metafor (R) uses it | Current Python | Recommended package call | Exact-match risk | Action |
|---|---|---|---|---|---|
| `quantile` (type 7) | forest/addpoly PI, plot.permutest, plot.vif, plot.gosh trim, print.gosh, print.tes, qqnorm envelope, rma.mv `rho.init`, selmodel plot, `IQR` (bw.nrd0) | **now** one helper `_rhelp.quantile7` everywhere (see the end of this file) | none: numpy's 'linear' method uses another expression | **Superseded.** The first recommendation (`np.nanquantile`) was wrong: on a 1,320-case oracle it differs from R in 207 cases (up to 54 ulp). R type 7 uses no fuzz and interpolates as `(1-h)*x[lo] + h*x[hi]` | **Done:** `_rhelp.quantile7` transcribes R 4.6.0 exactly (zero ulp on 1,320 + 660 na.rm cases) |
| `median`, `mean`, `var`, `sd` | rma.uni init (`var(yi)`), R2, selmodel bounds, fsn standardise | `np.median`, `np.mean`, `np.var/std(ddof=1)` | same | None; `ddof=1` is used everywhere checked | **Confirm** |
| `weighted.mean` | fsn (`misc.func.hidden.fsn.r:65,126`), ranktest:137 | inline `sum(w*y)/sum(w)` (w4_bias.py:900, 1683) | `np.average(x, weights=w)` | None for finite data. R `na.rm` drops NA in `x` only; inputs here are already NA-free | **Keep** inline (identical, no gain); `np.average` acceptable |
| `cor` (Pearson) | rma.uni R2 (`cor(yi, Xb)^2`) | `np.corrcoef` (rma_uni.py:1344) | `np.corrcoef` or `scipy.stats.pearsonr` | None | **Confirm** |
| `cor.test(method="kendall")` | ranktest | `_kendall_test` + `_ckendall_cdf` port of nmath `ckendall` (w4_bias.py:701-750) | `scipy.stats.kendalltau(x, y, method="exact"/"asymptotic")` | Medium. Values agree to 5e-13, but scipy's `auto` switches to exact by a different rule than R (R: n < 50 and no ties); with ties R uses its own variance and continuity handling. Would need explicit `method=` and tie tests | **Keep hand-written**: already R-exact; scipy needs the R decision rule re-coded around it, so no simplification |
| `rank` (average) | llplot | `scipy.stats.rankdata(method="average")` (w3_trace.py:84) | same | None | **Confirm** |
| `rank(ties.method="first")` | trimfill:92 | `np.argsort(kind="stable")` (w4_bias.py:431) | `scipy.stats.rankdata(method="ordinal")` | None | **Confirm** |
| `binom.test` | fsn (Rosenberg/Orwin binomial), tes | `_binom_test_two`, `_binom_test` (w4_bias.py:1206-1228) | `scipy.stats.binomtest(x, n, p, alternative).pvalue` | Low for integer `x`: scipy uses R's `relErr = 1+1e-7` rule; identical on test. scipy rejects non-integer `x`; `fsn` passes `kpos + fsnum/2` (R errors there when not integer, R would raise "'x' must be nonnegative and integer") | **Replace** in `tes` (integer x); in `fsn` either replace and let it raise like R, or keep the helper. Decide with lead; behaviour difference is the non-integer case |
| `qr` / `qr.solve` (`.invcalc`) | rma.uni `.invcalc`, rma.glmm Hessian check | `np.linalg.qr(mode="r")` + inverse (rma_uni.py:48); `pinv` (rma_glmm.py:824) | `np.linalg.qr`, `scipy.linalg.solve` | Low for full-rank inversion. Singularity test uses 1e-14 vs R's `qr.solve` tol 1e-7 on dqrdc2 pivots; edge cases only | **Confirm**; note tolerance difference |
| `lm(y ~ 0 + X)` coef NA pattern (redundant-predictor drop) | rma.uni/rma.mv/rma.glmm rank checks (`try(lm(...))`, `coef(lm())`) | `_lm_coef_na` (rma_uni.py:147): Gram-Schmidt reproducing dqrdc2 limited pivoting, tol 1e-7 | none: `np.linalg.qr` has no pivoting; `scipy.linalg.qr(pivoting=True)` is LAPACK dgeqp3 full pivoting and picks different columns; statsmodels OLS uses pinv | **High** if replaced: which columns R drops is decided by dqrdc2 (moves near-zero columns to the end, keeps order otherwise) | **Keep hand-written**: no Python package reproduces dqrdc2's column choice; matches R on both tests |
| `rankMatrix` | anova.rma nested-model check, `.chkmodels` | `np.linalg.matrix_rank` (SVD) | same | Low: Matrix default is also SVD-based with tol `max(dim)*eps*max(sv)`; numpy uses the same default tol | **Confirm** |
| `lm(..., weights=)` + `sigma()`, `summary()$adj.r.squared` | anova.rma (`s2.f`, `s2.r`), regtest (`lm(yi~0+X, weights=1/vi)`), rma.uni R2 for FE, rma.mv `total` | `_lm_wls` (w4_bias.py:509, full-rank only), `_lm_sigma2` via `lstsq` (uni_methods.py:1402), `lstsq` (rma_uni.py:1284, rma_mv.py:919) | `statsmodels.api.WLS(y, X, weights=w).fit()` (`.params`, `.bse`, `.scale`, `.rsquared_adj`) | Low for full-rank X; statsmodels uses pinv so rank-deficient X gives min-norm coefficients instead of R's NA, and its df uses matrix rank (matches R). Not installed | **Keep** (small, exact, no new dependency). statsmodels would only save ~15 lines and still need the NA pattern from `_lm_coef_na` |
| `glm(binomial / poisson)` IRLS | rma.glmm FE and QE fits (`glm(..., control=glmCtrl)`) | `glm_fit` (_glmm.py:69): R `mustart`, `|dev-devold|/(|dev|+0.1) < eps`, eps 1e-8, maxit 25, aliased coefs NaN | `statsmodels.api.GLM(..., family=Binomial(), offset=).fit(tol=1e-8, maxiter=25)` | Medium. statsmodels' default start differs from R `mustart`, its convergence test is on deviance but scaled differently, and aliased columns are not returned as NA. Converged fits agree to ~1e-8 only, which can move QE/LRT digits | **Keep hand-written**: it reproduces glm.fit's start, stopping rule and aliasing; statsmodels is not installed |
| `model.matrix` / `model.frame` / formulas | rma.uni/rma.mv/rma.glmm mods, scale, `contrmat`, rma.mv inner/random | own parser `model_matrix` (w2_formula.py:202) | `patsy.dmatrix` (installed, optional dep) or `formulaic.model_matrix` (not installed) | Medium-high. Simple `~ a + factor(b)` matches R treatment coding, but R's term ordering, `0 +`/`-1`, `I()`, `scale()`, interaction-without-main-effect coding and column names (`factor(b)B`) differ from patsy (`C(b)[T.B]`); metafor output names depend on R names | **Keep hand-written** for now; optional test: patsy behind the existing parser for the shapes the parser does not handle |
| `density` (Gaussian, bw.nrd0, FFT binning) | forest/addpoly PI shading, plot.gosh, plot.permutest, plot.vif | `r_density` port (w3_rfun.py:199) | `scipy.stats.gaussian_kde` | High: scipy evaluates exactly, R bins onto 2n points and uses FFT; relative difference ~3e-3 on test | **Keep hand-written** (R-exact to 1e-15) |
| `approx` (linear; `method="constant", f=1`) | plot.cumul, plot selmodel bands | `np.interp`; `searchsorted` step (tr_selmodel_confint_plot.py:362) | `np.interp` (linear); `scipy.interpolate.interp1d(kind="next")` for f=1 | Low | **Confirm** linear; keep step helper (one line, `interp1d(kind="next")` also handles ends differently from R `rule=1`) |
| `nearPD` (Matrix) | vcalc, matreg, rma.mv `.con.E`, `misc.func.hidden` | `_nearpd_corr` (vcalc.py:45) | none in allowed set (statsmodels `cov_nearest`/`corr_nearest` use a different algorithm) | High | **Keep hand-written** |
| `cov2cor` | print.rma.mv, rma.mv, vif, matreg | `_cov2cor` (_mv_optim.py:66) | none in numpy/scipy (`statsmodels.stats.moment_helpers.cov2corr` exists) | None | **Keep** (3 lines) |
| `scale(x, center, scale=FALSE)`; `scale()` in formulas | rma.uni `ymci`, formula `scale()` | `x - mean`; `nanstd(ddof=1)` (w2_formula.py:150) | same | None | **Confirm** |
| `tapply(cluster, cluster, length)` | vcalc:435 | numpy counts | `np.unique(..., return_counts=True)` or `pandas.Series.value_counts(sort=False)` | Low; R returns in sorted factor-level order, `np.unique` also sorts | **Confirm** |
| `pbinom/dbinom/dpois/choose` | rma.glmm log-likelihoods | scipy.special terms | `scipy.stats.binom.logpmf`, `poisson.logpmf`, `scipy.special.comb` | Low | **Confirm**; JSON row is "unconfirmed", can be upgraded after a logpmf spot check |
| `BiasedUrn` (`dFNCHypergeo` etc.) | rma.glmm conditional model | own `_fnch` code | none (`scipy.stats.nchypergeom_fisher` exists) | Medium: scipy's pmf algorithm differs from BiasedUrn at extreme odds | **Keep**; optional cross-check against `nchypergeom_fisher` |
| `optim`, `nlminb`, `nlm`, `uniroot`, `optimize`, `numDeriv::hessian` | all fitters | see JSON: scipy BFGS/L-BFGS-B, own Brent ports, own Richardson Hessian, own nlminb stand-in | `scipy.optimize.minimize`, `brentq`, `minimize_scalar` | High for nlminb/Nelder-Mead/Brent stop rules | **Keep** as recorded; `NLMINB-PLAN.md` covers nlminb |

## Summary of actions

- Replace (package reproduces R on oracle): `_binom_test` in `tes` to `scipy.stats.binomtest` (fsn non-integer
  case needs a decision). The `_quantile7` to `np.nanquantile` replacement made earlier was reverted in favour of one
  exact R transcription (see below).
- Keep hand-written, R-faithful: `_lm_coef_na` (dqrdc2 column choice), `glm_fit` (R IRLS start/stop/aliasing),
  `model_matrix` (R naming/coding), `r_density` (FFT binning), `_kendall_test` (R exact/ties rule),
  `_nearpd_corr`, optimisers.
- Confirm: everything else already uses the standard numpy/scipy call.
- No new dependency is needed. statsmodels would only touch `lm`/`glm`, and neither would match R's
  rank-deficient or start/stop behaviour without the existing helpers.

Not done: no tests run, no code changed, `docs-port/base-functions.json` not edited; statsmodels/formulaic
not installed so their numbers above are reasoning, not measurement.

## Code changes (integrator pass, 2026-11-28 evening)

- **quantile (type 7): one shared helper.** `src/metafor/_rhelp.py: quantile7(x, probs, na_rm=False)` transcribes
  R 4.6.0 `stats::quantile.default` for type 7: `index = 1 + (n-1)p`, `lo = floor`, `hi = ceiling`, interpolate as
  `(1-h)*x[lo] + h*x[hi]` only where `x[hi] != x[lo]`, NaN removed when `na_rm=True` (R `na.rm = TRUE`), an error
  otherwise. It replaces every type-7 call: `np.nanquantile` in `tr_print_permutest_gosh_profile_selmodel.py`
  (print.gosh) and `tr_missing_plot_methods.py` (plot.permutest, plot.vif trims), and `np.quantile` /
  `np.percentile` / `np.nanpercentile` in `tr_selmodel_confint_plot.py` (bootstrap CI), `tr_r_style_printing_...py`
  (print.tes power summary), `w3_qqnorm.py` (envelope), `rma_mv.py` (`rho.init`), `w3_rfun.py` (`bw.nrd0` IQR) and
  `w6_util.py` (`IQR`, na.rm). Oracle: `tests/port/oracle_basefn/make_quantile_oracle.R` (same seed and draws as
  Metafor.jl's oracle, 120 vectors x 11 probabilities = 1,320 cases, plus 60 vectors with NA x 11 = 660 na.rm cases).
  Test: `tests/test_base_functions_r.py::test_quantile7_oracle_zero_ulp` (zero ulp difference in all 1,980 cases;
  `np.nanquantile` differs in 207 of the 1,320).
- **subset (R `.chksubset`): one shared helper.** `_rhelp.chksubset` is now the only implementation (escalc,
  escalc_methods and reshape keep their old private names as one-line wrappers). rma, rma_mv and rma_glmm use it
  (they took 0-based positions before); rma_mh / rma_peto now stop at k = 0 as R does.
- No other base/stats function changed.
