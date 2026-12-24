# Possible R issues (for the user to review)

Cases where the evidence suggests R metafor 5.3-4 is wrong. Each entry says what R does, the evidence, and what the Python and Julia code do now.

## W4-1. permutest.rma.ls: pval.alpha is NaN for p2defn="px2", stat="test" (typo)
- **R does:** reads `x$zval.alpha.[j]`, which is NULL because the field is `zval.alpha`. The result is a NaN `pval.alpha`.
- **Evidence:** a misspelt field name in R's source; the real-R oracle (planning/w4/oracle-w4-permutest.json, rma.ls cases with these options) returns NaN. A value cannot be computed from a missing field, so the NaN is not a meaningful answer.
- **Python and Julia now:** both copy R and return NaN (src/metafor/w4_permutest_ls.py, src/port/w4_permutest_ls.jl). No behaviour change made; matching R is what the tests check. Decision needed: keep NaN (match R) or return the value R meant.

## W4-2. selmodel: the tau^2 = 0 likelihood-ratio fit uses the unscaled moderators
- **R does:** after the main fit R has put the original (unscaled) X back, but the tau^2 = 0 refit starts from values on the rescaled-X scale. For models with moderators this moves LRT.tau2 by up to 99% compared with refitting on the rescaled X.
- **Evidence:** the oracle (planning/w4/oracle-w4-selmodel.json, models with moderators) matches only when the quirk is reproduced; see planning/w4/selmodel-RESULT.md ("LRT for tau2"). R also does not check that fit's convergence.
- **Python and Julia now:** both reproduce R (src/metafor/_selmodel.py, src/port/selmodel.jl, comments "R quirk, reproduced"). No behaviour change made. Decision needed: keep R's value or compute the LRT on the consistently scaled fit.

Neither entry has a high-precision recomputation yet. Both are logged because the cause is visible in R's code, not because I measured a wrong value.

## JLB-1. predict.rma: the 'hetvar' length error reports the length of 'newvi'
- **R does:** `stop(paste0("Length of the 'hetvar' argument (", length(newvi), ") does not match the number of predicted values (", k.new, ")."))` (predict.rma.r, the `hetvar` branch). The number printed is the length of `newvi` (1 when `newvi` is not given), not of `hetvar`.
- **Evidence:** visible in R's source (`deparse(metafor:::predict.rma)`, line about `.expand1(hetvar, k.new)`); a call such as `predict(res, newmods = c(1, 2, 3), hetvar = c(0.1, 0.2))` reports "(1)" although `hetvar` has length 2.
- **Julia now:** prints the length of `hetvar` (src/port/uni_methods.jl, predict). The error is raised in the same cases as R; only the number in the message differs. Python not checked by this lane.

## JLC-1. rma.uni: misspelt or unknown 'control' names are dropped without a message
- **R does:** `con.pos <- pmatch(names(control), names(con)); con[c(na.omit(con.pos))] <- control[!is.na(con.pos)]` (rma.uni.r). A name that matches nothing, or matches two names partially (`tau2.m` matches `tau2.min` and `tau2.max`), is ignored silently, so `control = list(tau2.mx = 50)` fits with the default `tau2.max` and nothing tells the user.
- **Evidence:** visible in R's source; `rma(yi, vi, data = dat, control = list(tau2.xyz = 1))` runs without a warning in R 5.3-4.
- **Julia now:** the same partial matching as R (src/port/rma_uni.jl, `_match_control`), plus one warning per unknown name: "Unknown control argument ('tau2.xyz') disregarded." The fit itself is the same as R's. For rma.ls and rma.mv, unmatched names go to the optimizer as in R; because the optimizer is a BFGS stand-in, Julia names the controls it cannot use. Test: test/port/runtests_r50_fitter_interface.jl. Decision needed: keep the warning (recommended) or stay silent like R.

## JLC-2. rma.ls: a binding alpha bound can make nlminb fail
- **R does:** a bounded scale coefficient is optimised on the logit scale of (alpha.min, alpha.max), so an estimate at its bound sits at plus or minus infinity on that scale. With `alpha.max = c(5, 0.02)` on the simulated data of the test above, R stops with "Optimizer (nlminb) did not achieve convergence (convergence = 1)."; with 0.03 it converges and warns that the estimate is at its bound.
- **Evidence:** reproducible with test/port/oracle_r50/make_fitter_interface_r534.R (change 0.03 to 0.02). The failure comes from the transformation, not from the data.
- **Julia now:** uses the same transformation (so the same estimates where R converges); BFGS reaches the bound in both cases. Not a defect to fix in R's results; logged so that a user report of "Julia fits, R fails" is understood.

## PYD-1. selmodel: a fit without study labels gets labels "1", "2", ... (slab.null becomes FALSE)
- **R does:** selmodel.rma.uni() refits a non-ML model with `rma.uni(yi = x$yi, ...)`; the refit takes the labels from `attr(x$yi, "slab")`, which rma.uni() sets to 1:k even when the user gave none. The selection-model object then has `slab.null = FALSE`, so `forest(selmodel(res, ...))` labels the rows "1", "2", ... and uses the wider label column, while `forest(res)` writes "Study 1", "Study 2", ...
- **Evidence:** `res <- rma(yi, vi, method = "REML"); sel <- selmodel(res, type = "stepfun", steps = c(0.05, 1)); c(res$slab.null, sel$slab.null)` gives `TRUE FALSE` in R 5.3-4 (simulated data of tests/port/plots_user_path_oracle.R); the forest() layout of the two objects differs (areas 0.25 vs 0.40 for the label column).
- **Python now:** the refit in src/metafor/_selmodel.py drops the labels in both cases (also when the user gave them, which R keeps: a Python defect, reported to the lane that owns _selmodel.py). Decision needed for the unlabelled case: copy R ("1", "2", ...) or keep "Study 1", ... as for the original fit.

## ROSE-W1-1. rma.ls: with one alpha at its bound, nlminb can stop short of the constrained maximum
- **R does:** `rma(yi, vi, mods = ~ x, scale = ~ x, control = list(alpha.min = c(-3, -3), alpha.max = c(3, -2.434)))` on the Rose Wave 1 check data (k = 14, `set.seed(20261128)`, script below) returns alpha = (-2.6841, -2.4340) and logLik -5.7964, with the "(almost) equal to their lower or upper bound" warning.
- **Evidence:** in R, fixing the scale coefficients with `alpha = c(a1, -2.434)` gives logLik -5.7964 at a1 = -2.684, -5.2105 at a1 = -3, and -4.4416 at the free optimum a1 = -4.024. The free optimum is below the lower bound -3, so the constrained maximum is a1 = -3 (the bound), not R's interior point. R's answer is 0.586 log-likelihood units below it. optimizer = "BFGS" and "Nelder-Mead" both stop with "Error during the optimization". The likely cause is the logit map of (alpha.min, alpha.max) (see JLC-2): the gradient vanishes as the coordinate moves towards its bound, so nlminb stops early.
- **Python now:** returns alpha = (-3, -2.434) and logLik -5.210464, which equals R's log-likelihood at that point, with R's bound warning. So Python does not copy the defect. Its print therefore differs from R's in the location and scale tables. Minor side effect: the bounded fit also leaks about 35 numpy RuntimeWarnings ("invalid value encountered in scalar multiply", from `_optim.py` line 185 and scipy `_optimize.py`).
- **Scripts:** `/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/rose_w1/rose_w1.R` (R) and `rose_w1.py` (Python), section `BOTH-rma.ls-alpha-bounds-ignored`. Decision needed: none for Python. Any future parity test for this case should compare against the constrained maximum, not against R's estimate.

## INTEG-1. rma.ls: a second case where nlminb stops inside the alpha bounds (extends ROSE-W1-1)
- **R does:** on the integrator oracle data (`tests/port/oracle_integ/make_integ_r534.R`, `set.seed(20261129)`, k = 10), `rma(yi, vi, mods = ~ x, scale = ~ x, control = list(alpha.min = c(-3, -3), alpha.max = c(3, 0)))` returns alpha = (-2.6488, 0) and logLik -2.6059, with the bound warning.
- **Evidence:** in R, fixing `alpha = c(-3, 0)` gives logLik -2.3224, higher than R's own estimate; `optimizer = "optim"` and `"bobyqa"` stop with errors. The constrained maximum is at the corner (-3, 0).
- **Python now:** returns alpha = (-3, 0) and logLik -2.322392, equal to R's logLik at that point (test `test_bounded_rma_ls_warnings` in `tests/port/test_integ_r534.py` checks this, and that the warning matches R's text). Decision needed: none.

## INTEG-2. rma.glmm: lme4 leaves tau^2 at 1.8e-17 instead of 0, so print() shows "tau^2: 0" next to "tau: 0.0000"
- **R does:** on the Rose Wave 1 data (`rma.glmm(ai, n1i, ci, n2i, measure = "OR")`, `scratchpad/rose_w1/pya.R`, case PS07) lme4 returns tau^2 = 1.781498e-17. print.rma.glmm() formats tau^2 with `thresh = .Machine$double.eps*10`, so tau^2 prints as "0", but tau = 4.2e-9 is above the threshold and prints as "0.0000". The two lines disagree with each other.
- **Evidence:** `sprintf("%.6e", g$tau2)` in R 5.3-4; logLik is the same in R and Python (-35.83998) to 1e-10.
- **Python now:** the fit reaches the boundary exactly (tau^2 = 0), so both lines print "0" (this is ledger item PS-07, "partly"). The print code is the same as R's; only the optimizer end point differs. Decision needed: none (copying lme4's round-off is not sensible).

## INTEG-3. emmprep(): fails when the model data contain a column named 'x'
- **R does:** `emmprep()` subsets the stored data with `dat[x$not.na,,drop=FALSE]`. When the data is an escalc object, `[.escalc` evaluates the row index inside the data, so a data column named `x` masks the model object and R stops with "Cannot find the object/variable ('x$not.na') specified for the 'i' argument."
- **Evidence:** `dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg); dat$x <- dat$ablat; emmprep(rma(yi, vi, mods = ~ alloc, data = dat))` fails in R 5.3-4; without the `x` column it works.
- **Python now:** not affected (the data are subset by position). The integrator oracle therefore passes R a plain data frame. Decision needed: none for the ports; worth reporting upstream.

## PYD-1 update (integrator, 2026-11-28)
- Python's selmodel refit now keeps the input model's labels (R-faithful when labels were given) and its `slab_null`. For an unlabelled input this differs from R on `slab_null` only (R: FALSE, Python: TRUE; the labels 1..k are the same), so `forest(selmodel(res))` keeps "Study 1", ... as `forest(res)` does. Test: `test_selmodel_labels_after_refit` in `tests/port/test_integ_r534.py`.

## MSG-1. rma(): `randhet = TRUE` on a model without a scale part stops with "object 'opt.res' not found"
- **R does:** `rma(yi, vi, randhet = TRUE)` (a plain `rma.uni` call, no `scale`) first warns "Argument 'randhet' only relevant for location-scale models and hence ignored." and then stops with `object 'opt.res' not found`. The warning says the argument is ignored, so the call should fit the ordinary model.
- **Evidence:** R 5.3-4, 20 simulated studies (the smoke-matrix data): the call above returns the warning and then the error.
- **Python now:** warns with the same text (the old text named 'optbeta' by mistake; fixed) and fits the ordinary model. Test: `test_rma_randhet_warning_names_randhet` in `tests/test_overnight_parity_fixes.py`. Decision needed: none for the port; worth reporting upstream.

## plot.rma residual panel drops x axis label 11 (low value)

In the default four-panel plot of the BCG random-effects fit, the residual panel in R 5.3-4 labels the study axis 1 to 10 and 12. Ticks at 11 and 13 have no label. Probably ordinary base R label thinning, not a defect. Low value; recorded so it is not rediscovered. Figure: plots-shared/img/r/plotrma-r.png.
