# PROVENANCE-uni-methods (result methods), R metafor 5.3-4 (pinned 0031b3ea)

`uni_methods.py` was rewritten as a line-by-line port of predict.rma, confint.rma.uni/.mh/.peto, confint.rma.ls
(`confint_ls_methods.py`, with .profile.rma.ls), anova.rma (btt, X/L, Z, att, rhs, adjust, hyp, LRT, refit), vcov.rma (all
types), residuals.rma, weights.rma.{uni,mh,peto}, fitted, coef, df.residual, nobs, logLik, deviance, AIC, BIC, fitstats,
rstandard, rstudent, influence, cooks.distance, dfbetas, hatvalues, blup, ranef, leave1out for uni, ls, mh and peto.

## R quirks reproduced
- predict with a string `transf="exp"` ignores it (values stay untransformed); leave1out stores the string and printing
  it raises "invalid 'y' type in 'x && y'".
- anova for a rank-deficient ls case raises "object 'QSdf' not found".
- Unnamed `digits` vectors use the first element for every field.

## Measured gaps (override list `_GAP_IDS` in tests/port/test_uni_methods.py, rtol 2e-3)
- 74 ls cases (predict, coef, vcov, fitted, residuals, weights, anova, confint): same nlminb cause as in
  PROVENANCE-rma-uni.md. Largest measured: predict ci.ub 1.6e-3 (predict-ls-scale-only-ns), confint bounds 5.4e-6.
- 10 of 12 ls confint cases pass under the same rule.

## Not matched (2 failures)
- confint-ls_REML, confint-alpha1-ls_REML: upper bound of alpha.1 is 3.286 (port) vs 2.311 (R). The profile likelihood
  at alpha.1 = 2.3114 is 2.50 (exact, grid search over alpha.2), so R's inner nlminb fit did not reach the optimum and
  reported a root of its own non-converged curve. The port's profile is not monotone there (alpha.1 = 3 gives 6.67).
  Not reproducible without PORT.

## Harness changes (representation only)
- `fitstats` multi-model data.frame with junk deparsed column names is matched by column order.
- dict-of-dicts results use the expected column names when all are present.
- `.mat` rows given as scalars are wrapped in a list.

## nlminb for location-scale models (2026-11-30)
The location-scale fits behind these calls now use the translation of R's `nlminb()` (see PROVENANCE-rma-uni.md).
- Of the 78 call ids that used rtol 2e-3, 63 pass at the default tolerance. The other 15 keep a wider tolerance only
  for the quantities that come from the numerical Hessian of the scale part (37 entries in `_HESS_OVER`, 1e-7 to 2e-3,
  smallest step of the ladder that is at least 3 times the gap measured on arm64 macOS and x86-64 Linux).
- confint-ls_REML and confint-alpha1-ls_REML now pass: the profile refits stop where R's stop, so the upper bound of
  alpha.1 is 2.311 as in R (it was 3.286).
- predict-ls-scale-only-ns: ci.ub differs by 1.7e-3 (macOS) and 2.6e-3 (Linux); the tolerance stays at 2e-3, so the
  call passes on the first machine and fails on the second, as before.
