# Strict xfails off arm64 macOS: additions of 22 December 2026

This file adds to `XFAIL-OFF-ARM64-21dec.md`, which is left as it was. The owner's ruling of 21 December stands: strict xfails,
with reasons, for tests whose reference holds only on arm64 macOS. No tolerance, assertion or oracle was changed. On arm64 macOS
with the defaults every test named here runs un-marked.

Where this file and the older one disagree about an id (the older file lists some of them under "Left unmarked"), this file is
the newer statement.

## Conditions

* **R-order**: `not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)`, as in the older file.
* **neither**: the R-order path is off and `_fma.R_FUSES` is False, as in the older file.
* **Linux x86-64**: `sys.platform.startswith("linux") and platform.machine() == "x86_64"`. Used where the failure was measured on
  Linux x86-64 only (GitHub and Totoro) and where the reference is one that R on Linux x86-64 itself does not reproduce.

## Ids marked on 22 December (77)

### Reference recorded from R on arm64 macOS that R on Linux x86-64 does not reproduce (5, condition Linux x86-64)

| id | R 4.6.1 on Linux x86-64 (Totoro) | reference (R on arm64 macOS) |
|---|---|---|
| `tests/test_ucminf_r.py::test_ucminf_matches_r[wood]` | convergence 1 after 425 calls | convergence 4 after 445 calls |
| `tests/test_r21_fivenum_nmath.py::test_pgamma[upper_log-False-True]` | value 333: -4.8125946914942963e-185 | -4.8125946914940226e-185 |
| `tests/port/test_rtet.py::test_cell_probs_exact` | last cell 0.14272867109146639 | 0.14272867109146642 |
| `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-0.01]` | 1.5543122344752192e-15 | 1.11e-15 |
| `tests/port/test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-0.05]` | 2.2204460492503131e-16 | 1.11e-16 |

For the first two the port equals R on Linux bit for bit. The last two compare the rounding noise that `optimize()` returns for a mode
at 0. In `test_cell_probs_exact` the port also differs from R on Linux by one unit in the last place in one other cell.

### No R fit in the reference (1, condition R-order)

* `tests/port/test_selmodel_methods.py::test_selmodel[hack/stepcon/default]`: off the R-order path the original oracle is used, and
  for this case it holds R's error "Please install the 'Rsolnp' package to use this optimizer." instead of a fit.

### Not reproducible in R itself (5, without R installed)

* `tests/port/test_permutest.py::test_permutest[LSA6/exact]`, `[LSA6/skip.alpha]`, `[LSA6/att=2]`, `[LSA6/btt=2]` (condition R-order).
  Which permuted refits fail differs between R on Linux, R on arm64 macOS and the archived reference (12, 16 and 16 missing statistics
  for QM; 93, 97 and 99 for QS).
* `tests/port/test_glmm.py::test_options_control` (condition Linux x86-64). 33 option cases repeat the fit `OR.bcg.UM.FS.ML`; its
  standard error comes from glmer's finite-difference Hessian, which R does not reproduce beyond about 5e-5. The mark covers the whole
  test function, so on Linux x86-64 the other option cases of this function no longer guard against regressions.

### Tests that run R when the test runs (66, skipped on GitHub)

| ids | condition | cause |
|---|---|---|
| 22 `gl.` ids of `test_forest_dots_na_live_r.py` and `test_forest_dots_na_live_r_selfix.py` (`test_dots_and_na_action_equal_live_r`) | Linux x86-64 | standard error from glmer's finite-difference Hessian; lower limit of the summary polygon 1.76e-5 from live R |
| 30 `mvM.` ids of the same two files | R-order | the optimiser stops at a point that differs from R's in the last digits; polygons 2.85e-10 to 7.2e-10 from live R (tolerance 1e-10) |
| 11 `sm.` ids of `test_forest_dots_na_live_r_selfix.py` (`test_selmodel_measure_kept`) | neither | the same cases and the same mark as the 11 `sm.` ids of the first file |
| `tests/port/test_ranef_mv_rnames_live.py::test_kon`, `test_kon_level`, `test_kon_transf` | R-order | compared with live R at 1e-8, tighter than the optimiser's accuracy (sigma2 2.6e-7 to 8.1e-7 from R's; R's own optimisers differ by 1.3e-7 to 3.7e-7) |

### An older strict mark made strict on arm64 macOS only (1)

* `tests/test_r19_bobyqa_glmer.py::test_fit_matches_r_kind_b_live`: the mark `xfail(not EXACT)` was measured on arm64 macOS with
  `METAFOR_GLMM_EXACT=0` (540 evaluations). On Totoro the test passes (556 evaluations as in R), and with
  `OPENBLAS_CORETYPE=HASWELL` on the same machine it fails. The mark stays strict on arm64 macOS and is not strict elsewhere.

## Still red on Linux x86-64 and left unmarked (10 without R, 11 with R)

A strict mark would be red on another x86-64 machine for each of these. Measured on Totoro (AMD EPYC 9655, numpy 2.3.3) on 22 December
with four settings: the defaults; numpy's AVX-512 code paths switched off (`NPY_DISABLE_CPU_FEATURES`); OpenBLAS told to use its
Haswell kernels (`OPENBLAS_CORETYPE=HASWELL`); both.

| id | defaults | no AVX-512 in numpy | Haswell kernels | both |
|---|---|---|---|---|
| `test_vif_ls_print_16dec.py::test_render_vif_matches_R[ls/default/TRUE]`, `[ls/named_pval4/TRUE]`, `[ls/named_est2_pval3/TRUE]` | fail | fail | pass | pass |
| `test_uni_methods.py::test_method_call[confint-ls_REML]`, `[confint-alpha2-ls_REML]` | fail | pass | pass | pass |
| `test_rma_uni.py::test_rma_case[ls-btt]` | fail | fail | fail | fail |
| `test_sweep19_uni_k_eq_p.py::test_fixed_tau2_k_equals_p_se_tau2[DL-nan]`, `[HS-nan]`, `[HSk-nan]` | fail | fail | fail | fail |
| `test_helpers.py::test_helpers_case[transf.ztor.mode.tau2-1]` | fail | fail | fail | fail |

The same four runs show that marks of the older file are not stable across x86-64 machines either:

* `test_uni_methods.py::test_method_call[predict-ls-scale-only-ns]` (strict, R-order) passes unexpectedly, and is therefore red, with
  numpy's AVX-512 paths off and with the Haswell kernels (each alone; with both it fails as marked).
* `test_rma_uni.py::test_rma_case[ls-intercept-F]` and `test_uni_methods.py::test_method_call[predict-ns-ls_ML]` (unmarked) fail with
  both settings together and pass otherwise.

So the location-scale fits off the R-order path depend on the BLAS kernel and on numpy's vector code, and no list of marks can be
right for every x86-64 machine. The last three rows of the table fail in all four settings on Totoro, but the older file records
that the sweep19 ids, `ls-btt` and `tau2-1` pass on GitHub (run 50668623591), so they are left unmarked as well.

What is known about the causes:

* `transf.ztor.mode.tau2-1`: the density has two equal modes (plus and minus 0.9575). R on arm64 macOS and R on Linux x86-64 both
  return the positive one (0.95749697591980998 and 0.95749697591983773); the port returns the negative one on Totoro. The port's
  `optimize()` uses fused multiply-adds on every platform, as R does on arm64 macOS only, so on Linux its first trial point
  (-0x1.e36b3b248fb0ep-3) is not R's (-0x1.e36b3b248fb1p-3). The patch `p1a_rhelp_brent_rfma.diff` of the Linux review makes the
  port equal to R on Linux bit for bit here, and turns three other ids red there whose reference is rounding noise recorded on arm64
  macOS (`transf.ztor.mode.tau2-0.25`, `.targs-scalar`, `.targs-named-vector`: reference 0, R on Linux -1.67e-16). Not applied.
* `sweep19` (k = p with a fixed tau2): se(tau2) is 0/0 and its value is decided by the sign of a rounding error in tr(P). R on arm64
  macOS gives NaN for all four estimators; R on Linux x86-64 gives Inf for HE. The patch `p5_sweep19_k_eq_p_r_order.diff` makes
  DL, HS and HSk pass on Totoro and turns HE red there. Not applied.
* `ls-btt`, `confint-ls_REML`, `confint-alpha2-ls_REML`, the three `vif` prints: location-scale fits off the R-order path stop at a
  point that differs from the arm64 macOS reference by up to 2.2e-3 relative (`ls-btt`, `ci.ub.alpha`) or 4.9e-8 (`confint`).

With R installed one more id is red on Totoro:

* `tests/port/test_r14_small.py::test_cumul_decimal_tie_print_matches_r`, as the unexpected pass of an older strict mark (see the older
  file). `tests/port/test_p2_resolved_xfails_live_on_arm64.py` requires that mark to be strict and active whenever the R-order
  path is off, so it cannot be narrowed without changing that test.

`tests/test_bcg.py::test_table_adapter_example_emits_rows_and_matrix_parity` is not a platform difference: it passes on Totoro once
`src` is on `PYTHONPATH` for the child process (it did in the run of 22 December).

## Evidence

Totoro, whole suite, this branch against ce88d6ec (same commands, same machine):

| | ce88d6ec | this branch |
|---|---|---|
| without R (as on GitHub) | 22 failed, 27,243 passed, 138 xfailed | 10 failed, 27,271 passed, 149 xfailed |
| with R installed | 90 failed, 29,883 passed, 155 xfailed | 11 failed, 29,912 passed, 232 xfailed |

By test id: no test that passed before fails now; 11 (without R) and 77 (with R) went from failed to xfailed, 1 and 2 from failed to
passed; the 31 new ids pass or are skipped. Counts are from the junit files (an unexpected pass of a non-strict mark counts as passed).

Not verified: a GitHub run with these marks; the Rosetta proxy; arm64 Linux. The whole suite was not run on arm64 macOS with
`METAFOR_MV_RLINALG=0`.
