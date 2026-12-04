# Python escalc family: port fixes and re-run (2026-12-03)

R 5.3-4 is ground truth (R 4.6.0, library `/Users/z3437171/metafor-work/Rlib-5.3-4`). Worktree `/Users/z3437171/metafor-work/metafor-py-m2`. Tolerance unchanged: rtol 1e-10, atol 1e-12, never loosened. Nothing committed, no generator, docs-port or site edit.

## Result: 1,407 of 1,419 R cases pass (was 1,374); 12 fail (was 45)

| family (STRUCT key) | R cases | pass before | pass now | fail now |
|---|--:|--:|--:|--:|
| escalc (88 measures with a value case; HR, HD error only) | 999 | 990 | 993 | 6 (RTET 4, SMD1 and SMD1H 2) |
| escalc methods (summary, aggregate, head, `[`, `$`, `$<-`, rbind, cbind, print, format) | 46 | 16 | 46 | 0 |
| conv_2x2 | 52 | 52 | 52 | 0 |
| conv_delta | 74 | 74 | 74 | 0 |
| conv_wald | 66 | 66 | 66 | 0 |
| conv_fivenum | 120 | 114 | 114 | 6 (method "qe") |
| rcalc | 26 | 26 | 26 | 0 |
| vcalc | 36 | 36 | 36 | 0 |
| total | 1,419 | 1,374 | 1,407 | 12 |

R errors: 187 cases, Python raised the same text in 187 (unchanged). Largest gap among passing value cases: 7.96e-11 (conv_delta numerical derivative). Warnings: R warned in 92 cases, Python in 88, both 88; Python-only 0 (was 48); R-only 4 (NaNs produced for CVR/ROMC/CVRC and R2F; the port emits no such warning, not in the pass count).

Updated record: `py-escalc/record-escalc-py-fresh.json` (rebuilt by `make_record.py`; the `struct_proposal_for_gen_py` block now reads escalc 999/993 gaps true, escalc_methods 46/46 gaps false, conv_fivenum 120/114 gaps true, the others unchanged). Before-fix copies kept: `record-escalc-py-fresh.pre-fixes.json`, `compare-details.pre-fixes.json`, `run_py.pre-fixes.py`.

## What each reported difference turned out to be

| # | pilot item | verdict | action |
|---|---|---|---|
| 1 | GEN with a missing vi | Harness fault, not a port difference. The harness turned JSON null into NaN; escalc() (like R) wipes a pair on NaN but keeps a finite value next to NA. The port was right. | `run_py.py` decoder now uses the port's `NA` (R NA_real_). Test added. |
| 2 | R2F, ZR2F with r2i = 0 | Port difference, fixed. scipy `ncf.pdf` returns 0 at x = 0 for df1 = 2; R's `df()` (dnbeta) gives exp(-ncp/2). That zeroed the density, so vi was NA and escalc blanked yi. | `src/metafor/escalc.py`: at Fval = 0 and mi = 2 use exp(-ncps/2). |
| 3 | SMD1, SMD1H huge n | Improved, not closed (see below): scipy gammaln replaced by a translation of R's lgammafn for arguments above 10. | `escalc.py` `_rlgamma`, `_cmicalc`. |
| 4 | RTET zero cells | Left, documented (see below). | none |
| 5 | conv_fivenum "qe" | Left, documented (see below). | none |
| 6 | methods drop yi.names, vi.names | Port difference, fixed. The R-faithful state lives in the internal table (`escalc_info` was already right); the public `attrs` stayed empty on objects the methods build. | `src/metafor/escalc_methods.py` `_make_escalc`: pass the table's attrs and row names to the new object. |
| 7 | `[` resets row names | Same cause as 6 (public `row_names` not filled), fixed by the same edit. | same |
| 8 | aggregate, na.rm = FALSE, missing yi | Harness fault (same NaN-for-NA decoding as item 1). The port returns R's values once the input is a true NA. | decoder fix; test added. |
| 9 | numpy RuntimeWarning in 48 cases | Port difference, fixed. `r_round` added an NA-payload NaN with np.float64, which numpy warns about; R is silent. | `src/metafor/_rhelp.py`: plain Python float add. Test added (conv_2x2). |

### Left open, with cause

- SMD1 and SMD1H with n2i = 9e5 (2 cases, relative gap 9.3e-10 against rtol 1e-10). `cmicalc` is the same formula in both; the gap comes from lgamma at about 4.5e5, where the two lgamma terms (about 5.4e6) cancel to a result near 1. My R-algorithm translation matches R bit for bit at 449999.5 but is 1 ulp off at 449999 (R 5407632.6812225739, plain operation order 5407632.6812225748); 1 ulp of 5.4e6 is 9e-10 in cmi. Experiment: using `math.fma` for `(x-0.5)*log(x) + const` reproduces R's value bit for bit, i.e. this R build contracts the expression to a fused multiply-add (arm64). I did not hard-code fma (it would make results depend on the Python build and would be wrong against an x86 R). The change still helps: the port now follows R's lgamma algorithm, so for ordinary n (all other cases, mi = 500 etc.) the port agrees to 2e-13 and no case regressed. Verdict: platform rounding amplified by cancellation, not a translation error; expected to stay as a listed gap for n above about 1e5 per arm on arm64 R.
- RTET zero cells (4 cases). R's own value is numerical garbage (vi = 562949953.42, about 2^49, from a numerically differentiated Hessian of a flat boundary likelihood at maxcor = .9999); Python returns NA there, and for another table 8.04e7 against R 8.66e7 (7 percent). yi agrees. Not a clear translation difference and not reproducible without bit-identical numerical derivatives of an optimiser path; left as is. The old record already noted RTET as platform-dependent.
- conv_fivenum "qe" (6 cases, gaps 7e-8 to 3e-4). The add-on (`addons/estmeansd`) matches R's `qe.mean.sd` for the normal and log-normal fits to 1e-12 and for the gamma fit differs at 1e-8 (shape 2.1106804493648 against R 2.1106804430978). Cause found: R's L-BFGS-B stops at factr = 1e7 (about 2e-9 relative), and the gamma start-to-end path is sensitive to ulp-level differences in `qgamma` (scipy `gammaincinv` differs from R's `qgamma` by up to 5e-16 relative). Proof: multiplying the port's quantile by (1 + 4.4e-16) in the upper tail moves its gamma estimate to R's value (2.1106804430978 vs R 2.11068044309775). So it is optimiser termination plus ulp noise, not a translation error. `estmeansd` is also outside `src/metafor`; left as is. Fixing it would need a bit-exact R `qgamma` translation (R's AS 91 plus Newton steps), not attempted.

## Tests added (tests/port/test_escalc_w5_fixes.py, 7 tests, all pass)

Values from Rscript (metafor 5.3-4), tolerance rtol 1e-10, atol 1e-12: GEN keeps values next to NA; R2F/ZR2F with r2i = 0; `cmicalc` at mi = 5 to 1e6; yi.names and vi.names kept by head, `[`, summary, rbind, cbind, aggregate; `[` row names (1, 3, 5 and 2, 2.1, 5); aggregate values and na.rm = FALSE with a missing yi; no RuntimeWarning from conv_2x2. Run with `/Users/z3437171/metafor-work/runpy.sh tests/port/test_escalc_w5_fixes.py`. Against a copy of the source with the R2F and rounding fixes taken out, the R2F and warning tests fail (checked); the other five test behaviours that were harness faults or were already right once inputs are true NA, plus the new public-attribute behaviour.

## Regression checks (existing tests, run through runpy.sh)

| test file | result |
|---|---|
| tests/port/test_escalc_core.py | 2254 pass, 0 fail |
| tests/port/test_escalc_methods.py | 240 pass |
| tests/port/test_escalc_more.py | 3346 pass |
| tests/port/test_r50_conv_fivenum_helper.py | 10 pass, 4 skip |
| tests/port/test_r50_escalc_container_helpers.py | 11 of 11 |
| tests/port/test_helpers.py | 1121 pass |
| tests/port/test_vcalc.py, test_misc_vcalc_forms.py | 32 of 32, 4 pass |
| tests/port/test_tr_contrast_pair_vector_matrix_helpers.py | pass |
| tests/port/test_reshape.py | 979 pass |
| tests/port/test_tr_list_rma_vcovmat.py, test_tr_R_style_printing_of_bias_heterogeneity_influence_results.py | pass |
| tests/test_effect_sizes.py, test_bcg.py, test_dependent.py, test_base_functions_r.py, test_formula_shapes.py | pass |
| tests/port/test_rma_uni.py | 408 pass, 1 fail (`ls-norm`, alpha gap 2.9e-7): same failure with my edits reverted in a scratch copy, pre-existing |
| tests/port/test_print_rma.py | 492 pass, 29 fail: the same 29 with my edits reverted, pre-existing |

Not run: the plot suites and the remaining uni/mv/selmodel suites (they do not touch the changed code paths beyond `r_round`, which is only reached with NA input); say so if you want them.

## Edits (all surgical)

- `src/metafor/escalc.py`: R2F/ZR2F density at 0; `_rlgamma` and its use in `_cmicalc` for mi above 22.
- `src/metafor/escalc_methods.py`: `_make_escalc` passes `row_names` and `attrs`.
- `src/metafor/_rhelp.py`: one line in `r_round`.
- `planning/w5/py-escalc/run_py.py`: JSON null decoded as the port's NA (harness fault in items 1 and 8).
- `tests/port/test_escalc_w5_fixes.py`: new.
Note: the worktree has many other uncommitted changes from earlier work; `git diff` is not a clean picture of these edits.

## Time

About 13 minutes wall clock by the `date` stamps (10:00:45 to 10:13:06), including 3 diagnostic experiments (gamma/qe, lgamma fma, qgamma ulp) and the regression runs (about 4 minutes of test runtime).
