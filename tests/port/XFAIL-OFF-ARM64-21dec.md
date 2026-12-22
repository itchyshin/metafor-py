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

* **The GitHub check stays red with this branch.** Left unmarked on purpose (section "Left unmarked"): five ids that fail only on GitHub,
  six ids that fail on GitHub and on Totoro (added to this list on 21 December after a review; they were in no list before), and others that
  differ between machines. No GitHub run with the marks exists yet, so a strict mark could also pass there and turn red.
* **Any exception counts.** No mark sets `raises=`, so off arm64 macOS an unrelated error in a marked test is also reported as the expected
  failure. Off that platform the 98 ids no longer guard against regressions.
* **Linux arm64 is not covered.** The 20 bobyqa, uobyqa and glmer marks test for arm64 macOS, but the port's own switch
  (`metafor._bobyqa.FUSED`) looks only at the machine type. On Linux arm64 these ids would probably pass and turn red. Not run.
* **Reasons that are only part of the cause.** For `three_d` (evaluation sequence) the missing fused multiply-add is not enough: the
  objective itself also differs from R's by one last-place unit in `sin` or `pow`. For `three_d_npt7` that holds on the macOS x86-64 proxy
  only. On Totoro (Linux x86-64, glibc 2.39), with `metafor._bobyqa.FUSED` forced on and `--runxfail`, `three_d_npt7` passes and `three_d`
  still fails (`tests/test_r19_bobyqa_minqa.py`: 3 failed, 17 passed; the other two are `three_d_npt10` and `zero_start`, which carry an
  older mark). For the two selmodel path ids a further last-bit factor was not isolated.
* **Not a complete list for every configuration.** The lists name every id that failed in the last full run on Totoro (22a4cf5a, with R
  installed: 90 ids, all named below) and every failure of GitHub run 50668623591 that no later commit of this branch addresses. They
  do not name: (a) 38 ids that failed in that GitHub run, which was made at 0eb779cd, before the commits meant to repair them (a missing
  `metadat`, a missing `Rscript`, the density record in the plot traces and others); on Totoro at 22a4cf5a 37 of the 38 pass and one no
  longer exists, but no GitHub run confirms it; (b) ids that fail only on arm64 macOS with `METAFOR_MV_RLINALG=0` or only on the proxy, beyond
  the ones found so far: the whole suite was not run in either configuration (the three `test_kon` ids of the section "Five ids of the
  full Totoro run" were found to fail with the switch off only on 22 December); (c) tests that are skipped on GitHub because they need R and that were run on Totoro only.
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

"Mac, switch off" below means arm64 macOS with `METAFOR_MV_RLINALG=0` (the opt-out of the R-order path; not a published configuration).

Fail on Totoro only (pass on GitHub; pass on arm64 macOS with the defaults and with the switch off):

* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/default/TRUE]`
* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/named_est2_pval3/TRUE]`
* `tests/port/test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/named_pval4/TRUE]`
* `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-1]`

Fail on Totoro and on the Mac with the switch off (pass on GitHub and on arm64 macOS with the defaults). An earlier version of this list
called these six "Totoro only" (the switch-off result was measured on 21 December):

* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[DL-nan]`
* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[HS-nan]`
* `tests/port/test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[HSk-nan]`
* `tests/port/test_rma_uni.py::test_rma_case[ls-btt]`
* `tests/port/test_uni_methods.py::test_method_call[confint-alpha2-ls_REML]`
* `tests/port/test_uni_methods.py::test_method_call[confint-ls_REML]`

Fail on GitHub and on Totoro, pass on arm64 macOS with the defaults (six ids; all six are FAILED lines of GitHub run 50668623591 and fail on
Totoro at 22a4cf5a). On the Mac with the switch off the four permutest ids and the selmodel id fail too, and `test_options_control` passes.
None of the six is a last-digit difference:

* `tests/port/test_permutest.py::test_permutest[LSA6/att=2]`
* `tests/port/test_permutest.py::test_permutest[LSA6/btt=2]`
* `tests/port/test_permutest.py::test_permutest[LSA6/exact]`
* `tests/port/test_permutest.py::test_permutest[LSA6/skip.alpha]`
  The permutation p-values differ from the reference by up to about 1.5e-2 relative, so this is not rounding. The gap depends on the
  machine. For the test of the location coefficients (QM) and of the scale coefficients (QS): 1.47e-2 and 9.76e-3 in the GitHub run,
  1.18e-2 and 1.61e-3 on Totoro (measured again at ea4e2ca7), 5.78e-3 and 1.61e-3 on the Mac with the switch off. Some
  of the permuted refits fail, and which ones fail is not reproducible in R either: the number of missing permuted statistics is 12, 16 and
  16 (QM) and 93, 97 and 99 (QS) for Linux R, Mac R and the archived reference, with 16 to 104 positions differing between any two of them;
  the port has 20 and 100 on Linux. Twenty runs of R with the data moved by 1e-12 give 8 to 17 and 82 to 105. There is no stable reference
  for these four cases off the machine the reference was made on.
* `tests/port/test_glmm.py::test_options_control`
  33 cases (32 with `model="UM.FS"`, one `UM.RS`) are not in the Linux table of known gaps
  (`tests/port/data/glmm_known_gaps_linux_x86_64.json`). They are the same fit as the listed `OR.bcg.UM.FS.ML` (p-value gap 4.28e-4
  relative). Port against R on the same Linux machine: beta 1.3e-9, tau2 3.8e-8, standard error 5.6e-5. The standard error comes from
  glmer's finite-difference Hessian (step 1e-4), which is not reproducible beyond about 5e-5; see "Live-R forest ids" below, `gl.` cases.
* `tests/port/test_selmodel_methods.py::test_selmodel[hack/stepcon/default]`
  Off the R-order path the test compares with a reference that holds R's "Please install the 'Rsolnp' package" error, so it fails by
  construction. Against a real R fit the port's estimate off the R-order path is 0.1427356, Linux R 0.1427135, Mac R 0.1427136: 1.5e-4
  relative from R (3.4e-6 on the R-order path). The log-likelihoods differ by 6.7e-8 and the port's is the higher one, so the surface is flat
  there and the port's point is not the worse one.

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

Fail on arm64 macOS with the switch off and on neither Linux machine (not run on the proxy):

* `tests/port/test_forest_addpoly_regplot_pred.py::test_f_shade_predlim` (a rectangle colour: `#F1F1F1` against `#F2F2F2`)
* `tests/port/test_rma_uni.py::test_rma_case[ls-intercept-F]`
* `tests/port/test_uni_methods.py::test_method_call[predict-ns-ls_ML]`
* `tests/test_rma_mv_ucminf.py::test_ucminf_error_text_is_rs[kon_default]`

The 15 `mvM.` ids of `tests/port/test_forest_dots_na_live_r.py` also fail on the Mac with the switch off; they are listed with the live-R
forest ids at the end.

Fail on the proxy (and, for the last 15, on arm64 macOS with `METAFOR_MV_RLINALG=0`) but on neither Linux machine:

* `tests/port/test_rma_uni.py::test_rma_case[ls-optimizer-optim]`
* `tests/port/test_rma_uni.py::test_rma_case[ls-randhet]`
* `tests/test_r19_bobyqa_minqa.py::test_evaluation_sequence_matches_minqa[one_d]`
* `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10b/ninv]`
* `tests/test_r21_infl_bias.py::test_regtest_lm_values[eq10b/sei]`
* `tests/test_rma_mv_dfoptim.py::test_dfoptim_rma_mv_is_rs[...]`: the 15 cases other than `berkey_mads` (marked), `kon_hjk_badname` and `kon_nmk_nested` (pass)

## Five ids of the full Totoro run that were in no list (unmarked; added 22 December 2026)

The full suite at 22a4cf5a on Totoro (Linux x86-64; R 4.6.1 with OpenBLAS 0.3.26, metafor 5.3.4) gave 90 failures; five of them were in no
list of this document. Their causes were measured on Totoro at ea4e2ca7 on 22 December 2026, with the inputs passed between R and the port
as hexadecimal doubles. In none of the five does a user get a wrong result. None of the five is red on GitHub: four run R and are skipped
there, and the fifth passes there. All five pass on arm64 macOS with the defaults (the fifth only where pandas is installed and the
package is installed or `src` is on `PYTHONPATH`).

Run R when the test runs (skipped on GitHub). Fail on Totoro and on the Mac with the switch off:

* `tests/port/test_ranef_mv_rnames_live.py::test_kon`
* `tests/port/test_ranef_mv_rnames_live.py::test_kon_level`
* `tests/port/test_ranef_mv_rnames_live.py::test_kon_transf`
  `ranef()` of `rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district/school)` on `dat.konstantopoulos2011`, compared with R on the same
  machine at 1e-8 relative. On Totoro the district effects differ from R's by 1.9e-7 relative (3.0e-8 absolute, which is 2.5e-7 of their
  smallest standard error). The cause is the point where the optimiser stops: the port has sigma2 = 0.0722655683 and 0.0326502009, R
  0.0722655873 and 0.0326501970 (2.6e-7 relative). The likelihood does not separate these points: R's own log-likelihood at its nlminb,
  BFGS and Nelder-Mead stop points and at the port's point lies within 1.4e-11, which is the size of the rounding error of the evaluation (at one and the same point R and the port differ by 7.7e-12). R's three
  optimisers differ from each other by 1.3e-7 to 3.7e-7 in sigma2 and by 1.0e-7 to 2.6e-7 in the district effects, and R on Totoro differs
  from R on the Mac by 7.7e-7 and 6.3e-7. With sigma2 fixed at the port's values R and the port agree to 2.3e-11 (coefficients) and
  2.2e-10 (district effects). So the port's result is as good as R's; the test's 1e-8 is tighter than the optimiser's own accuracy. On
  arm64 macOS with the defaults the port stops at the same point as R (sigma2 is the identical double) and the ids pass; with the switch
  off the gap is 8.1e-7 in sigma2 and 6.6e-7 in the district effects, and the three ids fail. `test_berkey` of the same file passes
  on Totoro and on the Mac with the switch on and off.

Runs R when the test runs (skipped on GitHub). Red on Totoro only, as the unexpected pass of an older strict xfail:

* `tests/port/test_r14_small.py::test_cumul_decimal_tie_print_matches_r`
  The test carries a strict xfail off the R-order path (commit 6b88ccae), written for arm64 macOS with the switch off. On Totoro the
  R-order path is also off, but the test passes, so pytest reports `XPASS(strict)`. The case is a decimal tie: tau2 of the second
  cumulative step is 0.01705 up to the last bit. R on the Mac has 0.01705000000000000612 and prints 0.0171; R on Totoro has
  0.01704999999999999918 and prints 0.0170. The port has the same double as the R of its own machine on both (with the defaults) and
  prints the same digit, so on Totoro the printed text equals R's. With the switch off on the Mac the port has the lower double and
  prints 0.0170 where the Mac's R prints 0.0171: the case the mark was written for. In every case the two numbers differ by 4.4e-16
  relative and the print differs by one unit of the fourth decimal. To make the id green on Linux the condition of the older mark would
  have to name the platform as well; not changed here.

Fails wherever the package is not installed (not a platform difference):

* `tests/test_bcg.py::test_table_adapter_example_emits_rows_and_matrix_parity`
  The test starts `examples/bcg.py` in a new Python process. The setting `pythonpath = ["src"]` of `pyproject.toml` reaches pytest only,
  not that process, so without an installed package the example stops with `ModuleNotFoundError: No module named 'metafor_pilot'`. The
  Totoro run used the source tree without installing it. With `src` on `PYTHONPATH` the same test passes on Totoro (1 passed); on GitHub
  the package is installed (`pip install -e`) and the test is not among the failures of run 50668623591. On arm64 macOS it behaves the
  same: with `src` on `PYTHONPATH` and pandas installed the example runs and prints the expected rows, without `src` it stops with the same
  error. The example also needs pandas (the `tables` extra). No number is compared before the failure.

## Live-R forest ids that fail on Linux when R is installed (63, in two files; unmarked)

`tests/port/test_forest_dots_na_live_r.py` and its copy `tests/port/test_forest_dots_na_live_r_selfix.py` run R when the test runs and are
skipped when `Rscript` is absent, so they are skipped on GitHub and do not change the GitHub result. On Totoro, with R 4.6.1, metafor 5.3.4
and lme4 2.0.6 installed, the two files give 63 failed, 278 passed, 11 xfailed (the 11 xfailed are the marked `sm.` ids of the first file).
All 63 pass on arm64 macOS with the defaults. The comparison is with R on the same Linux machine, at 1e-10 relative.

* **`gl.` (11 ids in each file, 22): forest of `rma.glmm(model="UM.FS")` on BCG.** One number differs, the lower confidence limit of the
  summary polygon: R -1.0891173582811, port -1.08909822722112 (1.76e-5 relative). Measured on Totoro on 21 December: the port and R stop at
  the same point (both after 1684 evaluations; beta agrees to 1.3e-9, tau2 to 3.8e-8) and differ only in the standard error (port
  0.175558129, R 0.175567890, 5.6e-5 relative). The standard error comes from glmer's finite-difference Hessian of the deviance (lme4's
  `deriv12`, step 1e-4). The evaluated deviance is rough at about 3e-11, against a second difference of 6.5e-7, so this Hessian is not
  reproducible beyond about 5e-5: R's own `deriv12` gives standard errors from 0.1755574 to 0.1755694 (6.8e-5 spread) at 20 points within
  1e-9 of its stopping point, and the port's gives 0.1755544 to 0.1755727. Tightening lme4's inner tolerance (`tolPwrss` 1e-11) does not
  remove the roughness; its origin was not isolated. The standard error at the exact maximum (Richardson differences) is 0.175562229: the
  port is 2.3e-5 below it, Linux R 3.2e-5 above it, Mac R 1.6e-5 above it. So a Linux user does not get a wrong result: the port's standard
  error is as close to the exact one as R's, and the two differ in the fifth significant digit. On arm64 macOS the port repeats lme4's
  arithmetic operation for operation, which is why the ids pass there. Not checked: whether lme4 2.0-1 (the version the port follows) and
  2.0.6 (installed on Totoro) differ here.
* **`mvM.` (15 ids in each file, 30): forest of `rma.mv(mods = ~ablat)`.** Gaps 2.85e-10 to 7.2e-10 relative in the fitted-value polygons.
  Not traced. The 15 ids of the first file also fail on arm64 macOS with `METAFOR_MV_RLINALG=0`.
* **`sm.` (11 ids, copy only).** The same cases as the 11 marked ids of the first file ("Forest of a selmodel fit"), failing with the same
  gap (1.03e-10 in `3:polygon.x`). The copy has no mark.

* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.na.na.exclude]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.na.na.fail]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.na.na.omit]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.na.na.pass]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.opt.na.exclude]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.opt.na.fail]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.opt.na.omit]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.opt.na.pass]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.two]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.zzz]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[gl.zzzchr]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.colax]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.las]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.lwd]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.na.na.exclude]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.na.na.fail]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.na.na.omit]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.na.na.pass]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.exclude]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.fail]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.omit]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.pass]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.two]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.xpd]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.zzz]`
* `tests/port/test_forest_dots_na_live_r.py::test_dots_and_na_action_equal_live_r[mvM.zzzchr]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.na.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.na.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.na.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.na.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.opt.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.opt.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.opt.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.opt.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.two]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.zzz]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[gl.zzzchr]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.colax]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.las]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.lwd]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.na.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.na.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.na.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.na.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.opt.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.two]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.xpd]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.zzz]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_dots_and_na_action_equal_live_r[mvM.zzzchr]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.na.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.na.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.na.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.na.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.opt.na.exclude]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.opt.na.fail]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.opt.na.omit]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.opt.na.pass]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.two]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.zzz]`
* `tests/port/test_forest_dots_na_live_r_selfix.py::test_selmodel_measure_kept[sm.zzzchr]`
