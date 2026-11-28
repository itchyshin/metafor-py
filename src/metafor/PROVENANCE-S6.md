# Provenance, slice S6 (rma_glmm)

Source: R package `metafor` 5.3-4, pinned commit `0031b3e`, file `R/rma.glmm.r` (GPL-2.0-or-later,
Wolfgang Viechtbauer). This slice is distributed under the same licence. R's `lme4::glmer()` and `glm()` are
replaced by an own likelihood engine (`_glmm.py`); no lme4 code was read or copied, only its documented behaviour
and numerical output were used.

| Python | R origin | Status |
|---|---|---|
| `rma_glmm.rma_glmm` argument checks, data preparation (`escalc(OR)`, `drop00`, NA handling, model matrix, `btt`, `scaleX` rescaling and back-transform), heterogeneity tests, `I2`/`H2`, Wald/z/t tests, fit statistics | `rma.glmm()` | structure-copied |
| UM.FS: FE model, saturated model | `glm(~ 0 + X.fit + study)`, `glm(~ 0 + X.fit + study + study:group1)` | adapted: `_glmm.glm_binomial` (IRLS, LINPACK-style aliasing of later columns) |
| UM.FS, method ML | `glmer(~ 0 + X.fit + study + (0 + group \| study), nAGQ = 7)` | adapted: adaptive Gauss-Hermite likelihood, study intercepts profiled out per study (Newton), outer L-BFGS-B over (beta, theta) |
| UM.RS FE / saturated / ML | `glmer(... + (1 \| study))`, `glmer(~ 0 + X.QE + (1 \| study))`, `glmer(... + (group \|\| study))` or `(group \| study)` | adapted: Laplace (d = 2) or AGQ (d = 1) |
| covariance matrix of the fixed effects | `vcov.merMod` (finite-difference Hessian of the deviance) | adapted: `_glmm.observed_vcov`, central differences h = 1e-3 of the exact marginal log likelihood |
| `ll.ML <- ll.QE - 1/2 * deviance(res.ML)` (UM.FS ML) | same line | replicated, including R's use of lme4's *conditional* deviance (see below) |

Not ported: model `CM.EL` (needs BiasedUrn, raises `NotImplementedError`), `CM.AL`, measures other than OR,
packages GLMMadaptive/glmmTMB, `skiphet`, `slab`, `digits`, formula `mods` beyond what `rma_uni._to_matrix` accepts.
`cor=TRUE` (UM.RS) is implemented but UNVERIFIED against R (not in the oracle); `coding` other than 1/2 likewise.

## Findings about R's behaviour (verified with local R runs, same versions as the oracle)

1. For UM.FS + ML, `deviance(res.ML)` of a `glmerMod` is the conditional deviance (sum of squared deviance
   residuals at the conditional modes), not -2 logLik. R's reported `ll` is `ll.QE - dev_cond/2`; it is **not** the
   marginal log likelihood (that is about 17.7 lower on dat.bcg). The port returns R's quantity as `ll` and the
   true marginal value as `ll_marginal`.
2. For `nAGQ > 1`, `logLik(glmer)` equals the true marginal log likelihood minus the saturated-cell log likelihood
   (offset +69.17 on dat.bcg). This reaches R's `ll`, AIC, BIC for UM.RS with `method="FE"` (the nAGQ = 1 override
   happens only for `method="ML"`). Replicated via `cell_saturated_ll`; checked against R (not in oracle).
3. `vcov(glmer)` defaults to the inverse of a finite-difference Hessian of the deviance in (theta, beta), not to the
   RX/Schur-complement matrix (`use.hessian = FALSE`). For UM.FS (AGQ) the port's exact observed information agrees
   with R's to 1e-5. For UM.RS (Laplace) R's finite-difference Hessian is itself noisy (entries 0.2-1% off the exact
   Hessian at the same point), so se differs by 3.7e-3 and the Wald statistics by up to 7e-3; not reproducible.

## Measured gaps to the oracle (rtol; default test tolerance 1e-4)

| case | beta | se | tau2 / sigma2 | ll | QE.Wld | QE.LRT | notes |
|---|---|---|---|---|---|---|---|
| UM.FS-FE | 1e-11 | 1.3e-6 | | 2e-14 | 3e-11 | 2e-15 | R glm() convergence |
| UM.FS-ML | 2.7e-5 | 1.4e-5 | 5.7e-5 | 3.2e-6 | 3e-11 | 2e-15 | bobyqa stops short; dev 1.3e-4 |
| UM.FS-ML-mods | 1e-8 | 4e-7 | tau2 = 0 exact | 2e-13 | 1e-10 | 5e-14 | boundary, matches |
| UM.RS-ML | 8.5e-5 | 3.7e-3 | 7.6e-5 / 9.7e-6 | 8.8e-8 | 3.6e-3 | 2e-8 | se/QE.Wld: R's noisy Hessian |

At lme4's own fitted parameters the port reproduces R's conditional deviance to 1e-10 and R's ll to 1e-9 (UM.FS),
the Laplace ll to 1e-5 (UM.RS; lme4's PIRLS tolerance). The port's maximum is slightly higher than lme4's
(2e-7 in log likelihood for UM.FS), i.e. the port is at the exact optimum and glmer is not.

## Cost and feasibility

Fits take 2-4 s (k = 13; profile Newton plus L-BFGS-B). Not tested beyond k = 13. UM.RS + mods converged with
`success=False` from L-BFGS-B in a smoke run (tau2 near the boundary); not in the oracle, UNVERIFIED.
