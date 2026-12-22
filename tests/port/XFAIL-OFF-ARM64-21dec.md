# Strict xfails off arm64 macOS (21 December 2026)

Owner ruling of 21 December 2026: accept strict xfails, with reasons, for tests whose reference was recorded on arm64 macOS
(the platform the published parity labels are measured on) and which fail off that platform or off the R-order arithmetic path.
No tolerance, assertion or oracle was changed. On arm64 macOS with the defaults every test below runs un-marked and exact.

## Conditions

* **platform**: `not (sys.platform == "darwin" and platform.machine() in ("arm64", "aarch64"))`. The test passes on arm64 macOS on both
  arithmetic paths (checked with `METAFOR_MV_RLINALG=0`) and fails elsewhere.
* **R-order**: `not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)`. The test passes only on the R-order path, which is the default on
  arm64 macOS with Accelerate; it fails on other platforms and on arm64 macOS with `METAFOR_MV_RLINALG=0`.
* **neither**: `not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG) and not _fma.R_FUSES`. The test passes when at least one of the
  two arm64-only pieces is on (the R-order path, the fused multiply-add); it fails on other platforms. On arm64 macOS it runs un-marked,
  also with `METAFOR_MV_RLINALG=0`.

All marks are `strict=True`: a test that starts to pass where it is marked turns red.

## Evidence

Every id below failed in all three of:

1. **GitHub**: the log of GitHub Actions run 50668623591 (Linux x86-64; 139 failed, 3 errors).
2. **Totoro**: `planning/w5/p100-pytests-20dec/ci-failed.txt` (Linux x86-64; 147 ids).
3. **Proxy**: an x86-64 Python under Rosetta on the Mac (`arch -x86_64`, the `intel-python-env` of the platform checks), run on 21 December 2026
   before the marks were added.

After the marks: on arm64 macOS with the defaults the 14 touched files give the same result for every test id as before (no xfail and no skip added);
on the proxy all 87 marked ids report `xfailed` and none reports `XPASS(strict)`; on arm64 macOS with `METAFOR_MV_RLINALG=0` the 42 R-order ids
report `xfailed`. Not verified: a real GitHub runner with the marks, Linux arm64, and Linux with `METAFOR_MV_RLINALG=1`.

The 11 selmodel forest ids were added later on 21 December and have their own evidence, given in their section; the three statements above
are about the first 87 ids.

## Limits of these marks (added after an independent review on 21 December 2026)

* **The GitHub check stays red with this branch.** Five ids that fail only on GitHub are left unmarked on purpose, with others that differ
  between machines (section "Left unmarked"). No GitHub run with the marks exists yet, so a strict mark could also pass there and turn red.
* **Any exception counts.** No mark sets `raises=`, so off arm64 macOS an unrelated error in a marked test is also reported as the expected
  failure. Off that platform the 98 ids no longer guard against regressions.
* **Linux arm64 is not covered.** The 20 bobyqa, uobyqa and glmer marks test for arm64 macOS, but the port's own switch
  (`metafor._bobyqa.FUSED`) looks only at the machine type. On Linux arm64 these ids would probably pass and turn red. Not run.
* **Reasons that are only part of the cause.** For `three_d` and `three_d_npt7` (evaluation sequence) the missing fused multiply-add is not
  enough: the objective itself also differs from R's by one last-place unit in `sin` or `pow`. For the two selmodel path ids a further
  last-bit factor was not isolated.
* **Evidence outside this branch.** `planning/w5/p100-pytests-20dec` is a local folder and is not in the repository. The GitHub log is in the
  Actions run named above.

## Marked ids (98)

### No fused multiply-add (bobyqa / uobyqa replay) (20)

The references are the trial points and evaluation counts of R's minqa (Fortran) on arm64 macOS, where the compiler fuses multiply-adds. The port reproduces that arithmetic bit for bit on arm64 only (`metafor._bobyqa.FUSED`); on x86-64 a trial point differs in the last bit between the 6th and the 13th evaluation and the path then parts (GitHub log: `rosen_box` 191 evaluations where R has 234, `rosen_free` 290 vs 412; uobyqa `cheb6` 191 vs 135, `powell4` 324 vs 307, `rosen` 120 vs 101, `rosen_rho` 141 vs 116; glmer stage-1 replay parts at point 7).

| id | condition |
|---|---|
| `tests/test_r19_bobyqa_glmer.py::test_stage1_replay_is_bitwise` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[bound_active]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[rosen_box]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[rosen_free]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[three_d]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[three_d_npt7]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[bound_active]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[maxfun_hit]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[one_d]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[one_d_bound]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[rosen_box]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[rosen_free]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[three_d]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[three_d_npt10]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[three_d_npt7]` | platform |
| `tests/test_r19_bobyqa_minqa.py::test_points_bitwise_when_fed_r_values[zero_start]` | platform |
| `tests/test_uobyqa_minqa.py::test_points_and_result[cheb6]` | platform |
| `tests/test_uobyqa_minqa.py::test_points_and_result[powell4]` | platform |
| `tests/test_uobyqa_minqa.py::test_points_and_result[rosen]` | platform |
| `tests/test_uobyqa_minqa.py::test_points_and_result[rosen_rho]` | platform |

### 64-bit long double and R's arithmetic in selmodel (8)

R's `mean()`, `sd()`, `colMeans()` and `scale()` accumulate in C long double, which is a 64-bit double on arm64 macOS (where the reference was recorded) and 80-bit on x86-64; the result differs in the last bit (GitHub log: `bcg` -0.7406503812109357 vs R -0.7406503812109358). `molloy` and `bcg_ablat` agree everywhere and are not marked. The two likelihood traces differ from the first evaluation on (`bcg/negexp/greater`) or in the evaluation count (`kon/truncest/less`: 725 vs R 723).

| id | condition |
|---|---|
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[bcg]` | platform |
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[bcg_ablatc]` | platform |
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[bcg_year]` | platform |
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[hackshaw]` | platform |
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[kon]` | platform |
| `tests/test_r21_selperm.py::test_r_mean_sd_colmeans_scale_bitwise[raudenbush]` | platform |
| `tests/test_r21_selperm.py::test_selmodel_path_bitwise_from_r_start[bcg/negexp/greater]` | platform |
| `tests/test_r21_selperm.py::test_selmodel_path_bitwise_from_r_start[kon/truncest/less]` | platform |

### Badly conditioned or degenerate regressions (10)

`test_r21_infl.py`: X'WX has condition number about 1e9 (uncentred year), so another rounding moves the leave-one-out statistics by 1e-10 to 1e-9 relative, above the 1e-10 tolerance (GitHub log: rstandard `resid[4]` -0.07150482993460239 vs R -0.07150482994930046). `test_r21_infl_bias.py` eq10: every yi is equal, so the slope's z is a ratio of rounding errors (GitHub log: `eq10/vi` -1.278 vs R -1.687).

| id | condition |
|---|---|
| `tests/test_r21_infl.py::test_cooks_distance` | platform |
| `tests/test_r21_infl.py::test_influence` | platform |
| `tests/test_r21_infl.py::test_influence_btt2` | platform |
| `tests/test_r21_infl.py::test_rstandard_conditional` | platform |
| `tests/test_r21_infl.py::test_rstandard_marginal` | platform |
| `tests/test_r21_infl.py::test_rstudent` | platform |
| `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10/ninv]` | platform |
| `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10/sei]` | platform |
| `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10/sqrtninv]` | platform |
| `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10/vi]` | platform |

### Plot traces (2)

`cum.tau`: R's `colorRamp()` interpolation is one fused multiply-add on arm64 macOS; elsewhere a colour channel on a rounding boundary differs by 1 (GitHub log: `segments.col[42]` R `#D70026` vs port `#D70027`). `L_re/pplot`: the rma.ls fit behind the profile stops at a slightly different alpha off arm64 macOS and the grid differs by 3.8e-6 at its ends (tolerance 1e-6 relative).

| id | condition |
|---|---|
| `tests/port/test_cov_plots2.py::test_plot_trace_equals_r[cum.tau]` | platform |
| `tests/test_profile_p100_profile2.py::test_profile_plot_true_draws_as_r[L_re/pplot]` | platform |

### rma.mv optimiser traces off the R-order path (11)

The references are R's evaluation traces and fits on arm64 macOS with Accelerate. Off the R-order path the objective differs in the last bits; bobyqa's points differ bit for bit from the 16th evaluation on (GitHub log: 192 of 318 values for `kon_default`; `kon_stopval` 162 evaluations vs R 161), and ucminf / mads stop at points that differ from R's by more than the 1e-10 tolerance (`kon_ml` 1.4e-9, `berkey_mads` 4.9e-10 relative). Not marked: `test_nloptr_fit_is_rs[berkey_un]` (passes everywhere) and the 15 other dfoptim cases (they fail on the proxy and with the switch off on the Mac, but pass on both Linux machines).

| id | condition |
|---|---|
| `tests/test_rma_mv_dfoptim.py::test_dfoptim_rma_mv_is_rs[berkey_mads]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_bobyqa_named]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_default]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_ftol]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_ml]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_stopval]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_xtol]` | R-order |
| `tests/test_rma_mv_nlopt.py::test_nloptr_fit_is_rs[kon_xtolabs]` | R-order |
| `tests/test_rma_mv_ucminf.py::test_ucminf_fit_is_rs[berkey_un]` | R-order |
| `tests/test_rma_mv_ucminf.py::test_ucminf_fit_is_rs[kon_ctl]` | R-order |
| `tests/test_rma_mv_ucminf.py::test_ucminf_fit_is_rs[kon_ml]` | R-order |

### Printed text of location-scale fits (33)

The printed text of a location-scale fit is bound to the BLAS R ran with. On the R-order path the port is compared with R's Accelerate text (`oracle_uni/ls-print-identical.json`) and is identical; off it the port is compared with the archived text and differs in a printed digit (GitHub log: `text differs`). Four ids (`print-d2-ls_REML`, `summary-d2-ls_REML`, `summary-vec-d-ls_REML`, `summary-vec-d-ls_knha`) equal R's text on arm64 macOS on both paths, so their condition is the platform.

| id | condition |
|---|---|
| `tests/port/test_print_rma.py::test_print_case[anova-Za-Z]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-d2-ls_REML]` | platform |
| `tests/port/test_print_rma.py::test_print_case[print-d6-ls_ML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-d6-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-d6-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-d6-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-digits-named-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-digits-named-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-digits-named-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-num-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-showfit-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-showfit-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[print-showfit-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-d2-ls_REML]` | platform |
| `tests/port/test_print_rma.py::test_print_case[summary-d6-ls_ML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-d6-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-d6-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-d6-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nolegend-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nolegend-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nolegend-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nostars-ls_REML]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nostars-ls_knha]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-nostars-ls_scale_only]` | R-order |
| `tests/port/test_print_rma.py::test_print_case[summary-vec-d-ls_REML]` | platform |
| `tests/port/test_print_rma.py::test_print_case[summary-vec-d-ls_knha]` | platform |
| `tests/port/test_print_rma.py::test_print_case[summary-vec-d-ls_scale_only]` | R-order |

### Location-scale fits and their methods (3)

`ls-norm`: a nearly unidentified scale coefficient (se.alpha about 4.5e4); off the R-order path the optimiser stops at alpha -24.16167229 where R has -24.16168301 and se.alpha differs by 4 percent. `ls-scale-int`: on x86-64 `ci.ub.alpha` differs by 1.2e-8 relative (passes on arm64 macOS on both paths, so its condition is the platform). `predict-ls-scale-only-ns`: `ci.ub` differs by 3.3e-3 relative off the R-order path.

| id | condition |
|---|---|
| `tests/port/test_rma_uni.py::test_rma_case[ls-norm]` | R-order |
| `tests/port/test_rma_uni.py::test_rma_case[ls-scale-int]` | platform |
| `tests/port/test_uni_methods.py::test_method_call[predict-ls-scale-only-ns]` | R-order |

### Forest of a selmodel fit (11)

R's BFGS does not converge for `selmodel(type="stepfun")` on BCG (delta about 96.8), so last-bit differences in the DL fit and in the likelihood grow about 1e4-fold into the plotted polygon (tolerance 1e-10 relative, live R). Measured on arm64 macOS: largest gap 4.97e-14 with the defaults, 1.96e-11 and 4.5e-11 with one of the two arm64-only pieces off (all 11 pass), and all 11 fail with both off (`METAFOR_MV_RLINALG=0` and `metafor._fma.R_FUSES` False). On Linux x86-64 all 11 fail (first gap 1.03e-10 in `3:polygon.x`). Evidence after the mark: arm64 macOS with the defaults and with `METAFOR_MV_RLINALG=0`, 11 passed each (no xfail); Totoro (Linux x86-64, `-n 0`), 11 `xfailed`, no `XPASS(strict)`. Not verified with the mark: a GitHub runner and the proxy.

| id | condition |
|---|---|
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.na.na.exclude]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.na.na.fail]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.na.na.omit]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.na.na.pass]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.opt.na.exclude]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.opt.na.fail]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.opt.na.omit]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.opt.na.pass]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.two]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.zzz]` | neither |
| `tests/port/test_forest_dots_na_live_r.py::test_selmodel_forest_matches_live_r[sm.zzzchr]` | neither |

## Left unmarked (a strict xfail would be red on another machine)

Fail on Totoro only:

* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[DL-nan]`
* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[HS-nan]`
* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[HSk-nan]`
* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/default/TRUE]`
* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/named_est2_pval3/TRUE]`
* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/named_pval4/TRUE]`
* `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-1]`
* `tests/port/test_rma_uni.py::test_rma_case[ls-btt]`
* `tests/port/test_uni_methods.py::test_method_call[confint-alpha2-ls_REML]`
* `tests/port/test_uni_methods.py::test_method_call[confint-ls_REML]`

Fail on GitHub only:

* `tests/port/test_pyfix17_stepcon.py::test_stepcon[bcg/4]`
* `tests/port/test_pyfix18.py::test_stepcon_bcg_ml3_from_r_start`
* `tests/port/test_tr_rma_model_object_utilities.py::test_update[ls_method-ls-None-kw13]`
* `tests/port/test_tr_rma_model_object_utilities_formula_model_matrix_update_simulate_.py::test_update[ls_method-ls-None-kw13]`
* `tests/port/test_w5_pyfix4.py::test_rma_ls_ml_flat_likelihood_converges_like_R`

Fail on the Linux machines but not on the proxy, so the cause is inferred only (`test_fit_matches_r_kind_b_live` is an existing strict xfail that passes unexpectedly on Linux):

* `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-0.01]`
* `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-0.05]`
* `tests/port/test_rtet.py::test_cell_probs_exact`
* `tests/test_r21_fivenum_nmath.py::test_pgamma[upper_log-False-True]`
* `tests/test_ucminf_r.py::test_ucminf_matches_r[wood]`
* `tests/test_r19_bobyqa_glmer.py::test_fit_matches_r_kind_b_live`
* `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-1]` (listed above: Totoro only)

Fail on the proxy (and, for the last 15, on arm64 macOS with `METAFOR_MV_RLINALG=0`) but on neither Linux machine:

* `tests/port/test_rma_uni.py::test_rma_case[ls-optimizer-optim]`
* `tests/port/test_rma_uni.py::test_rma_case[ls-randhet]`
* `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[one_d]`
* `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10b/ninv]`
* `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10b/sei]`
* `tests/test_rma_mv_dfoptim.py::test_dfoptim_rma_mv_is_rs[...]`: the 15 cases other than `berkey_mads` (marked), `kon_hjk_badname` and `kon_nmk_nested` (pass)
