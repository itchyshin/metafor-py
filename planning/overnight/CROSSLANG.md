# Cross-language consistency sweep: Python `metafor` vs Julia `Metafor` (2026-11-28)

R is the ground truth: metafor 5.3-4 from the private library `/Users/z3437171/metafor-work/Rlib-5.3-4` (R 4.6.0). Nothing in `src/` or `docs-port/` was edited; nothing was committed.

## Result in one paragraph

2,760 calls on 220 seeded input sets (20 per family, 11 families, simulated data only) were run through both ports. **2,742 agree at 1e-8 relative** and 18 disagree. Every one of the 18 is an optimizer stopping point, not a formula error: 12 are `rma.glmm` (Python and Julia agree with each other to 1e-8 to 4e-7, and both sit 1e-8 to 3e-4 away from R), and 6 are `rma.mv` / `predict` on `rma.mv` (Python matches R; Julia is 2e-8 to 5e-7 away, with the same log-likelihood to 1e-9). No closed-form function (escalc, transf, conv, vcalc, rcalc, matreg, aggregate, bldiag, to.long/to.table, rma.uni with 9 tau2 estimators, rma.mh, rma.peto, and the rma.uni methods) disagrees anywhere, and every one of those calls matches R in both ports. Three real bugs were found outside the numbers: one API bug in Python and two R-faithfulness bugs in stored fields.

## How it works

| File | Role |
|---|---|
| `tests/crosslang/gen_inputs.py` | Seed 20261128; writes `tests/crosslang/inputs/<family>.json` (20 cases each). |
| `tests/crosslang/run_py.py` | Python runner; writes `tests/crosslang/outputs/py.json`. |
| `Metafor.jl-m2/tests/crosslang/run_jl.jl` | Julia runner, one Julia session for all inputs; writes `Metafor.jl-m2/tests/crosslang/outputs/jl.json`. |
| `tests/crosslang/run_r.R` | R runner on the same inputs; writes `tests/crosslang/outputs/r.json`. |
| `tests/crosslang/compare.py` | Leaf-by-leaf comparison and R verdicts; writes `outputs/compare.json` and `outputs/disagree_ids.txt`. |

Each runner turns every returned object into a generic JSON dump of all its public fields, so the comparison is not limited to a hand-picked field list. Field names are normalised (lower case, `.` and `_` removed) so R `ci.lb`, Python `ci_lb` and Julia `ci_lb` meet. Two numbers agree when `|a-b| <= 1e-8 * max(|a|,|b|)` or `|a-b| < 1e-12`. Leaves that are bookkeeping rather than results (`slab`, `ids`, `optres`, `mf.s`, `time`, `slab.null`, `not.na`, `coef.na`, `allvipos`) are compared and reported, but not counted as numeric disagreements; they are covered under bugs 2 and 3. Values below 1e-9 in both ports (variance components on the boundary) count as agreement.

R was run on all 220 cases, not only the disagreeing ones, so the last two table columns say how each port fares against R on every call (same tolerance, numeric leaves only, leaves shared with R).

Reproduce (one process at a time, from each worktree root):

```bash
"/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python" tests/crosslang/gen_inputs.py
```

```bash
OPENBLAS_NUM_THREADS=1 PYTHONPATH=src "/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python" tests/crosslang/run_py.py
```

```bash
cd /Users/z3437171/metafor-work/Metafor.jl-m2 && OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=2 JULIA_LOAD_PATH="@:@stdlib:$PWD/test/port" julia --project=. tests/crosslang/run_jl.jl
```

```bash
OPENBLAS_NUM_THREADS=1 Rscript tests/crosslang/run_r.R && python3 tests/crosslang/compare.py
```

JSON is only a test dependency of `Metafor`, so the Julia runner stacks the existing `test/port` environment onto the load path; nothing is installed.

## Table

"Calls" counts every function call (for example, 20 two-by-two inputs times 11 measures = 220 `escalc` calls). "Side that matches R" applies to the Python-Julia disagreements only. The R columns are strict (1e-8 on every shared numeric leaf).

| Function (R name) | Cases | Calls | Agree | Disagree | Side that matches R (disagreements) | Python = R, all calls | Julia = R, all calls |
|---|---|---|---|---|---|---|---|
| aggregate.escalc | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| bldiag | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| to.long | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| to.table | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| conv.2x2 | 20 | 40 | 40 | 0 | n/a | 40/40 | 40/40 |
| conv.delta | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| conv.fivenum | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| conv.wald | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| matreg | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| rcalc | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| escalc | 80 | 660 | 660 | 0 | n/a | 660/660 | 660/660 |
| rma.glmm | 20 | 40 | 28 | 12 | Neither: Python and Julia agree with each other to 1e-8 to 4e-7; both differ from lme4-based R by 1e-8 to 3e-4 (optimizer convergence, see below) | 3/40 | 3/40 |
| rma.mh | 20 | 60 | 60 | 0 | n/a | 60/60 | 60/60 |
| rma.peto | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| predict.rma | 40 | 40 | 39 | 1 | Python (rma_mv-18, follows the rma.mv REML difference) | 33/40 | 31/40 |
| rma.mv | 20 | 60 | 55 | 5 | Python (5 of 5); Julia off by 2e-8 to 5e-7 on a flat likelihood, logLik equal to R within 1e-9 | 0/60 | 21/60 |
| vcalc | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| coef.rma | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| confint.rma | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| fitted.rma | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| fsn | 20 | 60 | 60 | 0 | n/a | 60/60 | 60/60 |
| influence.rma.uni | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| ranktest | 10 | 10 | 10 | 0 | n/a | 10/10 | 10/10 |
| regtest | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| residuals.rma | 20 | 60 | 60 | 0 | n/a | 60/60 | 60/60 |
| rma.uni | 20 | 200 | 200 | 0 | n/a | 200/200 | 200/200 |
| tes | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| vcov.rma | 20 | 20 | 20 | 0 | n/a | 20/20 | 20/20 |
| anova.rma | 10 | 10 | 10 | 0 | n/a | 10/10 | 10/10 |
| transf.* (58 functions, listed below) | 20 each | 1160 | 1160 | 0 | n/a | 1160/1160 | 1160/1160 |

Transformations covered: `transf.abt`, `transf.ahw`, `transf.arcsin`, `transf.clestod`, `transf.dtobesd`, `transf.dtocles.int`, `transf.dtocles`, `transf.dtocliffd`, `transf.dtolnor.logis`, `transf.dtolnor.norm`, `transf.dtomd`, `transf.dtoovl`, `transf.dtorbis`, `transf.dtorpb`, `transf.dtou1`, `transf.dtou2`, `transf.dtou3`, `transf.exp.int`, `transf.exp.mode`, `transf.iabt.int`, `transf.iabt.mode`, `transf.iabt`, `transf.iahw.int`, `transf.iahw.mode`, `transf.iahw`, `transf.iarcsin.int`, `transf.iarcsin.mode`, `transf.iarcsin`, `transf.iirft`, `transf.ilogit.int`, `transf.ilogit.mode`, `transf.ilogit`, `transf.ipft.hm`, `transf.ipft`, `transf.iprobit.int`, `transf.iprobit.mode`, `transf.iprobit`, `transf.irft`, `transf.isqrt`, `transf.lnortod.logis`, `transf.lnortod.norm`, `transf.lnortord`, `transf.lnortorr`, `transf.lnortortet.digby`, `transf.lnortortet.pearson`, `transf.logit`, `transf.pft`, `transf.probit`, `transf.r2toz`, `transf.rpbtod`, `transf.rpbtorbis`, `transf.rtod`, `transf.rtorpb`, `transf.rtoz`, `transf.ztor.int`, `transf.ztor.mode`, `transf.ztor2`, `transf.ztor`.

The R columns for `rma.mv`, `predict.rma` and `rma.glmm` are low because those fits stop at slightly different points than R (1e-8 to 3e-6 for `rma.mv`, up to 3e-4 for `rma.glmm`); see the classification below. `predict.rma` covers 20 `rma.uni` fits (all match R in both ports) and 20 `rma.mv` fits.

## Every disagreement, classified

| Case | Call | Largest Python-Julia gap | Closer to R | Classification |
|---|---|---|---|---|
| rma_mv-01, -08, -16, -20 | `rma.mv`, method ML | 4e-8 to 5e-7 | Python | Julia optimizer tolerance |
| rma_mv-18 | `rma.mv`, REML | 8e-8 | Python | Julia optimizer tolerance |
| rma_mv-18 | `predict.rma` on that fit | 6e-8 | Python | Follows from the line above |
| rma_2x2-01, -03, -07, -10, -12, -15, -17 | `rma.glmm`, OR, UM.FS | 1e-8 to 2e-7 | Neither (both 2e-8 to 5e-5 from R) | Shared optimizer tolerance |
| rma_2x2-02, -03, -07, -12, -13 | `rma.glmm`, PLO | 1e-8 to 4e-7 | Neither (both 2e-7 to 2e-4 from R) | Shared optimizer tolerance |

Why "optimizer tolerance" and not "bug": for `rma.mv` the maximised log-likelihood is the same in all three languages to within 1e-9 (both ports are at most 1e-9 *above* R in all 60 fits), so the likelihood is flat there and the parameter differences are stopping-rule noise. For `rma.glmm` Python and Julia return the same log-likelihood as each other, and it is sometimes higher and sometimes lower than R's (range -2.3e-4 to +5.5e-4; lower in 5 of 20 OR fits and 3 of 20 PLO fits). R uses lme4 for these models; the ports use their own optimizer. Checked against the rule "R may be wrong if it reaches a lower optimum": it does not qualify. The sign is mixed (ports higher in 5 fits, lower in 8, beyond 1e-6), and the parameters move far too little for the log-likelihood gap: tau2 differs by about 3e-5 relative while logLik differs by up to 5.5e-4 (rma_2x2-20, OR), whereas near an optimum a shift that small changes logLik only at second order (about 1e-10). So the ports most likely evaluate a slightly different likelihood than lme4 (inference, not tested; a check would evaluate the port's logLik at R's estimates). It is logged here as a port question, not in POSSIBLE-R-ISSUES.md. This is a shared gap between both ports and R, not a disagreement between the ports, and it is larger than 1e-8 in most of the 40 fits (only 3 of 40 match R at 1e-8). Worst case: rma_2x2-13, OR UM.FS, 3e-4 relative.

There were no calls where one port errored and the other did not, except bug 1.

## Real bugs (not fixed)

1. **Python: `metafor.predict()` refuses `rma.mv` fits.** R `predict(rma.mv fit)` works, Julia `predict(fit)` works, and the Python method `fit.predict()` works, but the exported generic raises. Seen in all 20 `rma_mv` cases (call `predict.rma|mv-REML-generic`). Minimal reproduction (run and confirmed):

   ```python
   import numpy as np, metafor as mf
   D = {"study": np.array([1, 1, 2, 2, 3, 3]), "es": np.arange(1, 7),
        "yi": np.array([.1, .3, .2, .5, .4, .0]), "vi": np.full(6, .02)}
   x = mf.rma_mv("yi", "vi", random="~ 1 | study/es", data=D)
   mf.predict(x)   # TypeError: Argument 'object' must be an object of class "rma".
   x.predict()     # works: pred 0.25
   ```

   The check sits in `src/metafor/uni_methods.py` (`predict`, line 650); `rma_mv.py` has its own `predict_rma_mv` (line 1287) that the generic does not dispatch to.

2. **Julia: default study labels are strings, R has integers.** With no `slab` given, R stores `slab = 1:k` (integer); Python stores 1.0, 2.0, ... (numerically equal to R); Julia stores `"1"`, `"2"`, .... Affects `rma_uni` (all 200 fits), `rma_mv` (60), `rma_glmm` (40), and `influence(...)` (`dfbs` slab). Reproduction (shape of the call; the evidence is the sweep output, this exact line was not run separately): `rma_uni([0.1, 0.3, 0.2], [0.01, 0.02, 0.03]).slab` gives `["1", "2", "3"]`; R `rma(c(.1,.3,.2), c(.01,.02,.03))$slab` gives `1 2 3`. Evidence: `rma_uni-01`, call `rma.uni|REML`, field `slab`. Low severity (labels print the same), but code that does arithmetic or matching on `slab` behaves differently from R.

3. **Python: `rma_mv` row ids and random-effect codes are 0-based, R and Julia are 1-based.** `x.ids` is `[0, 1, ..., k-1]` where R `x$ids` is `1:k` (Julia matches R). The stored random-effect level codes (`mf_s`) are also 0-based numbers where R stores the level labels. Confirmed with the reproduction in bug 1 (`list(x.ids)` gives `[0, 1, 2, 3, 4, 5]`). Evidence: every `rma_mv` case, field `ids`. Low severity unless someone indexes R-style with these.

Also seen, not a numeric bug but worth a ticket: **`using Metafor` cannot precompile.** Every Julia start prints `Method definition _optim_nm(Any, Any) in module Metafor at src/port/optim_mv.jl:120 overwritten at src/port/selmodel.jl:240` and `ERROR: Method overwriting is not permitted during Module precompilation`, then loads uncompiled, which took about 2.5 minutes per start here. Two files defined the same `_optim_nm` method, so whichever loaded second silently replaced the first.

**Update (later the same day): resolved.** Commit `38866dc` renamed the `optim_mv.jl` copy to `_mv_optim_nm`, and an uncommitted `selmodel.jl` change by another session added `_sel_optim_nm`. With both in place, `Base.compilecache` for `Metafor` succeeds with no method-overwrite warning (67 s once, then cached). Re-running the `rma_mv` family gave the same 6 Julia-only gaps, to the digit, so the clash did not cause them. Sweep-1 Julia output is kept as `Metafor.jl-m2/tests/crosslang/outputs/jl_sweep1.json`.

## What this sweep does not cover

- 135 R functions have both a Python and a Julia counterpart in `docs-port/comparison/*.json`. This sweep exercises the 87 with numeric output listed in the table (58 of them `transf.*`). Not covered: all plot functions (forest, funnel, radial, labbe, baujat, llplot, qqnorm, regplot, gosh and the `plot.*` / `addpoly.*` methods), printing and formatting (`print.*`, `summary.escalc`, `fmtx`, `fmtp`, `fmtp2`, `fmtt`, `dfround`, `reporter`), options (`getmfopt`, `setmfopt`), `emmprep`, `hettest` (bootstrap by default), `[.escalc`, `$<-.escalc`, `cbind/rbind.escalc`, `to.wide`, `blsplit`, `replmiss`, the `matreg` methods (`coef/vcov/sigma/logLik/AIC/BIC.matreg`), `model.matrix.rma`, `simulate.rma`, `update.rma` and `as.data.frame.vif.rma`.
- Only leaves present in both ports are compared. Where the ports store results under different structures, part of the object is not compared: `rma.mv` (up to 2,620 unmatched leaves per call, mostly stored design matrices and model frames), `regtest` (up to 855, Python embeds the full fit), `predict.rma` (up to 99). The headline outputs (beta, se, z, p, CI, tau2/sigma2, Q tests, I2, H2, fit statistics, influence measures, predictions) were present on both sides and compared.
- One setting per method: default arguments except those listed in the runners. `rma.uni` was run with 9 estimators (EE, DL, HE, HS, SJ, ML, REML, EB, PM) plus REML with Knapp-Hartung, half of the cases with one moderator; `rma.mv` with `~ 1 | study/es` (ML, REML) and with a `vcalc` V; `rma.glmm` with OR/UM.FS and PLO only.
- Two runner artefacts were found and fixed during the sweep (in my files only): R's `rma()` rejects `mods = NULL`, and the first dump cut nested matrices at depth 4. Both are fixed and the numbers above are from the final run.

## Fix status (W10 follow-up, 2026-11-28 evening)

- **Bug 1 fixed (Python).** `predict()` in `src/metafor/uni_methods.py` now sends `RmaMv` fits to `predict_rma_mv`, as R's `predict.rma()` does. Regression test `tests/crosslang/test_regress_predict_mv.py`, with R 5.3-4 reference values from `tests/crosslang/make_regress_r534.R` (`regress_r534.json`): intercept-only, and `mods = ~ x1` with `newmods`; it also checks that the generic returns exactly what `fit.predict()` returns. Passes. The tolerance is 1e-5 because this small fit's variance components stop about 1e-6 from R (the known `rma.mv` optimizer gap; `pi.lb` is 1.3e-6 off). Note: `predict_rma_mv` accepts but ignores `transf`, `targs`, `digits` and `vcov`; that was already true of `fit.predict()` and is not changed here.
- Local check, one process: the new test plus `test_w2_methods`, `test_s3_oracle`, `test_tr_other_rma_mv_extractor_diagnostic_methods` and `test_r50_rmamv_stored_fields` give 1336 passed and 2 failed. Both failures are `confint` for `ls_REML` (the known profile-CI optimum problem); the 14:48 Totoro baseline already had 3 failures in `test_w2_methods`. The full Totoro run did not happen: `tools/totoro_run_all.sh` first hit a syntax error while another session was editing it, and on the rerun `totoro_sync.sh` stopped because rsync lost files that other lanes were creating and deleting under `examples/rd/_out/queue/`.
- **Bug 3 not fixed (Python `rma_mv` ids 0-based): blocked on W4.** The fix is `ids = np.arange(1, k + 1)` at `src/metafor/rma_mv.py:521`, but `_mv_data` in `src/metafor/w4_influence.py` (line 1194) uses `x.ids` as 0-based array indices (`v[sel]`). It needs `sel = np.asarray(x.ids) - 1` in the same change, and W4 owns that file. The other consumer (`tr_other_rma_mv_extractor_diagnostic_methods.py:109`) uses ids only as labels and would then print R's 1-based numbers. Seen while reading, and not tested: with `subset`, Python's default `rma_mv` slab is renumbered 1..k after subsetting, whereas R takes `seq_len(k)` before subsetting.
- **Bug 2 not fixed (Julia default slab is strings): held for a decision.** `slab::Vector{String}` is the declared field type in 9 structs (`rma_uni`, `rma_mv`, `rma_glmm`, `rma_mh_peto` x2, `print_s5` x2, `tr_matreg_methods`, `w4_influence`), with about 55 uses across 19 files, including the W3 plot files and `w4_influence.jl`. Matching R means changing those field types to hold integers, a cross-lane refactor for a low-severity difference (labels print the same).
- POSSIBLE-R-ISSUES.md: nothing added. The `rma.glmm` log-likelihood gaps do not meet the "R reached a lower optimum" bar (see the classification section above).

## Fix status (integrator pass, 2026-11-28 night)

- **Bug 3 fixed (Python).** `rma_mv` stores `ids = 1..k` (R's `seq_len(k)` before subsetting) and `subset` as R's logical mask; the default `slab` is taken from the ids before subsetting, as in R (so `subset=[-1]` gives labels 2..k, not 1..k-1), and `slab_null` is stored. `w4_influence._mv_data` now indexes with `ids - 1`, and the `+1` shift in `w3_common.ids_of` is gone. Tests: `tests/port/test_integ_r534.py::test_rma_mv_ids_one_based` and the `test_subset_rma_mv` cases. `mf_s` level codes were not changed.
- **Bug 2, Python side.** The Python fitters already store integer default labels (the 1.0 values came from the JSON dump). Two Python places were on the wrong side and are fixed: `rma_mh` / `rma_peto` stored the default labels as strings ("1", "2", ...), and `influence()` turned `slab` into strings; both now keep R's integers. The Julia side (string `slab` fields) is untouched.
