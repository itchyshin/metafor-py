# Provenance (slice S1)

Source: R package `metafor` 5.3-4, pinned commit `0031b3e` (GPL-2.0-or-later,
Wolfgang Viechtbauer). This port is distributed under the same licence.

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
| `_optim.numderiv_hessian` | `numDeriv::hessian(method="Richardson")` (`genD`) | ported (d=0.1, eps=1e-4, r=8 as metafor passes) |
| `_optim.minimize_newton` (location-scale optimiser) | `nlminb()` (PORT) | **adapted, not ported**: scipy BFGS + Newton polish with analytic gradient |
| `_model_matrix` (formula parser) | `model.matrix()` | adapted; supports numeric terms, `factor()`, `-1`/`0`, `+`, treatment-coded categoricals only |
| `predict/confint/anova/fitstats/leave1out/blup/ranef/rstandard/rstudent/hatvalues/cooks_distance/influence/dfbetas` | corresponding `*.rma` methods | structure-copied |
| `rma_mh` (OR/RR/RD), `rma_peto` | `rma.mh()`, `rma.peto()` | structure-copied; 2x2 tables built via S1 `escalc` |

Not ported (raise `NotImplementedInPort`): `method="GENQM"`, `confint(type="genq")`, `tau2=Inf`,
`optbeta`/`randhet`, fixed `alpha`, `link="identity"`, `rma_mh` IRR/IRD, `predict(type="prob")`,
`predict` for `rma.ls`, list-valued `btt`.

Conventions: `btt`/`att` are 1-based (as R stores them); `subset` is a bool mask or 0-based indices;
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
| `_mv_optim.MVLik.optimise` | `nlminb()` call in `rma.mv()` | **replaced** (see below) |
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
