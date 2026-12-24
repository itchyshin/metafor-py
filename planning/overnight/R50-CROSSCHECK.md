# R 5.0-1 cross-check (skeptic review)

All reference values come from installed R 4.6.0 with metafor 5.0-1. This is an "R 5.0-1 cross-check", never "R 5.3-4". Some differences below may be 5.0-1 vs 5.3-4 differences. I could not test that, because only 5.0-1 is installed.

## Verification of the claims
- I re-ran all 6 Python test files and all 6 Julia test files. Every claimed count matched.
- Julia fit_statistics gives 80 ok and 3 FAIL at the check level. Its testset total reads 9/2, because the testset counts differently.
- Julia was run on 1.10, and the escalc file was also run on 1.13.4. The 1.13 load error (`$yi` in a docstring) did not reproduce: `src/port/escalc_methods.jl` now contains `x\$yi`, and 36/36 pass on 1.13.4. Someone fixed it in the meantime.
- Oracle JSONs: all 6 are identical in the Python and Julia copies. Each records the R and metafor version. I re-ran 3 of the 6 scripts (conv_fivenum, escalc_helpers, containers) in scratch, and the output was identical to the stored JSON. The other 3 were not re-run.
- Data are simulated or hand-made (set.seed). No metadat references were found in any script.
- Oddity: conv_fivenum_helper.json has `r_version: "5.0.1"`, which is the metafor version, not the R version. Cosmetic.

## Results
| Function family | Python | Julia | Interpretation |
|---|---|---|---|
| fit_statistics | 59/73; all 14 failures are rma_mv and rma_mv_ML (AIC, BIC, logLik, deviance, nobs, df_residual, fitted) | 80/83 | **Python: real gap.** The `uni_methods` generics reject RmaMv (`_chk_rma`). The stored fit_stats values already equal R, so only the methods are missing. **Julia: real gap** for `df_residual(RmaMv)`, which has no `k_eff` field (x2). The `rma_mv_ML` fitted check is off by 2.9e-8 relative on one small element (abs about 4e-10). That is optimizer noise, not a bug. The tolerance was not loosened, so it stays recorded as a failure. |
| conv_fivenum_helper | 12/14 as written; 14/14 with `test=False` (ad hoc check in scratch, test file unchanged) | 24/24 | **Test problem, not an implementation gap.** The oracle was generated with `test=FALSE`, but the Python test used the default `test=True`. R itself also returns NA with `test=TRUE` (checked). The fix is to pass `test=False` in the Python test, as the Julia test does. The R errors for bc/qe/mln/blue under norm (estmeansd and metaBLUE not installed) are only checked as "raises" on the port side. |
| design_matrix_and_reporter_text | 7/8; model_matrix 6/6; reporter on moderator model fails on message text | 19 pass, 1 not ported | **Python: minor real gap.** It refuses a model with moderators, but the message differs from R 5.0-1's "Cannot currently use reporter...". The wording may differ in 5.3-4, so it is unconfirmed. **Julia:** the moderator refusal matches. The intercept-only report text is not ported (known). |
| containers_result_types | 121/136, 1 skipped | 14/16 | **Python numeric:** 7 fields (RmaLs tau2 and pval, RmaMv pval, RmaGlmm se, zval, ci_ub, vb) are 1e-8 to 7e-8 off. This is optimizer or Hessian noise (RmaGlmm vs lme4), not a bug. Recorded, not loosened. **Python names:** 8 `names` failures are missing R internal slots (chksum*, call, version, time, outdat.f). By design the port does not carry these, so the test is over-strict. A few look worth reviewing (Matreg `digits`, RmaMv `vi.f`/`ni.f`/`s.levels`, cumul `data`). **Julia:** cumul lacks `data`, and permutest lacks `ddf`, `digits` and `skip.beta`. permutest `ddf` may be a 5.0-1 vs 5.3-4 difference. The Julia test covers only ListRma, not the other outputs in the JSON. |
| escalc_container_helpers | 11/11 | 36/36 | Pass. The Julia test does not cover escalc_info (subset, rbind, cbind, aggregate); that is a coverage gap in the test. |
| r_style_frame_and_vector_containers | 9/22 | 54/84 | **Mostly features not ported by design** (R print, head, attr, rclass, attributes for non-frame types). The Python test measures R-style presentation that has no Python equivalent, so it is over-reaching. **Julia, probably real and cosmetic:** the EscalcFrame show output has trailing spaces on every line, which R does not have. Missing `rclass` for vectors, matrices and NamedVec is a real gap. Missing R-style print for RList, RArray, RFactor and NamedVec is a real gap. `head` and `rownames` are not defined for NamedVec, and `attr` does not expose built-in attributes. |

## Suggested next steps (nothing changed here)
1. Allow RmaMv in the Python `uni_methods` generics, and add `k_eff` or a `df_residual` method for RmaMv in Julia.
2. Add `test=False` to the Python conv_fivenum test.
3. Decide whether the R internal slot-name comparisons are wanted at all.
4. Check the reporter and permutest messages and names against a 5.3-4 run when one is available.

## Gap fixes (independent regression check)

Python only; run with the repo venv and PYTHONPATH=src. No baseline copy of the edited files exists, so "before" counts come from the fixers' reports and MORNING-2 section 3.

- fit_statistics: 72 of 73 (was 59). The one left is rma_mv_ML.fitted at 2.9e-8 relative, optimizer noise, tolerance unchanged.
- conv_fivenum: 14 of 14. The test now passes test=False, as the oracle script did. R's default is test=TRUE. This is a test-side fix, no tolerance touched.
- containers: 122 of 136 (was 121), 14 failures remain: 7 numeric fields at 1e-8 to 7e-8 (optimizer or Hessian noise), 7 `names` failures that are R internal slots the port does not carry.
- Regressions: S1 84, S2 37, S5 15, W1 escalc 2254, helpers 1121, reshape 979, W2 rma 401 passed and 8 failed, W2 mhpeto not re-run here, W4 influence 692, robust 385, W5 matreg 1 and vcalc 1 (single-function tests, pass), W5 mv 8, W6 util 7. All equal the MORNING-2 baseline.
- W2 methods: 1293 passed, 2 failed (confint for rma.ls with REML). The failing code is in w2_confint_ls.py, which the fixes did not touch, and `confint` does not call any changed function.

Review findings (not fixed, reported):
1. `nobs(RmaMv, all=True)["subset"]` is wrong. RmaMv stores `subset` as an integer index array, `nobs` sums it as if it were a boolean mask. Example: 13 kept rows out of 14 gives 78 (sum of indices 0..12) instead of 13. RmaUni stores a boolean mask, so it is correct there. The 5.0-1 oracle does not exercise this.
2. `RmaMv.s_levels_f` is set equal to `s_levels` (levels after NA removal). In R, `s.levels.f` is copied before NA removal, so a level that only has NA rows is kept in R and dropped here.
3. `digits` is stored as None when not given. R stores the `.set.digits` default vector. Only the name is checked by the test.
4. `_chk_rma_any` is used only by the generics R defines once for class "rma" (logLik, deviance, AIC, BIC, fitstats, nobs, df.residual, fitted). predict and confint still reject RmaMv. Reviewed against R 5.0-1 semantics: consistent. `vi_f`, `ni_f`, `k_eff = k`, `p_eff = p` and `slab_null` match R.
