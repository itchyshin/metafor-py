# py-p100-profile2-20dec (20 December 2026)

Scope: metafor-py's profile against live R metafor 5.3-4 in the three areas of jl-p100-profile2-20dec (several rma.mv profiles, parallel and ncpus, the drawing of profile(..., plot = TRUE)). Same 59 cases, the same R oracle (regenerated live here, byte-identical to the Julia lane's oracle.json), full-precision inputs, tolerance relative 1e-6 plus absolute 1e-8; text, errors and graphics traces exact.

Base: py-p100-merge3-20dec (603005c0). py-p100-behav-20dec (0d135a87) merged at afd0da1b, clean.

## Result

| | before the fixes (603005c0) | after (head) |
|---|---|---|
| profile_mv | 28 of 29 | 29 of 29 |
| profile_parallel | 12 of 15 | 15 of 15 |
| profile_plot | 11 of 15 | 15 of 15 |
| total | 51 of 59 | 59 of 59 |

After: numbers 3560 of 3560, text 74 of 74, traces 14 of 14, R errors raised 8 of 8 with the same text, largest relative gap among matches 7.2e-14. Logs: harness/run-before-fix.log, harness/run-final.log.

## What was wrong (fixed, commits 941433bf and c5d12f96; tests 5401f67f)

1. parallel and ncpus were not checked. R stops on `parallel = "multicore", ncpus = 0` ("Argument 'ncpus' must be >= 1.") and on an unknown parallel value; R also switches "no" with ncpus > 1 to "snow" and "snow" with ncpus < 2 to "no". The port now runs R's checks in R's order in profile for rma_uni, rma_mv, rma_ls and selmodel.
2. profile(..., plot = True) did not draw. R's profile draws by default and, with several components, calls profile once per component, so each panel is labelled from its own fit ("Restricted Log-Likelihood" for REML) and `...` arguments such as refline reach every panel. The port now draws through `draw_profile`, which follows that route; `plot_profile` keeps the route of R's `plot(profile(x))`, which labels "Log-Likelihood". The port's default stays `plot=False` (R: TRUE), which is a deliberate difference, not changed here.
3. rma_mv with struct GEN (`~ year | district`, kon): Z.G1 %*% G %*% t(Z.G1) used NumPy's summation order. M is ill-conditioned there, the first objective value differed from R by 2e-9 relative, nlminb stopped with false convergence and a BFGS fallback gave tau2 off by about 1e-5 and two profile points where R gives NA. With the R-order switch on (the macOS arm64 default), the product now goes through R's matprod; all 1017 objective values of that fit equal R's to the bit.

## Opt-out (Mac defaults off)

With METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0, METAFOR_GLMM_EXACT=0: 54 of 59; five rma_mv cases fail (V_slope/profile and four confidence bounds off by about 1e-6 relative). profile already carries the Mac-only notice with paths rma_uni and rma_mv; the new group profile2_profile_mv is added to the tables by check_pp2.py. Evidence: docs-port/records/setaside-evidence-pp2/.

## Other runs at this head

- rma_mv cases of the py-fits-r14 comparison (185 cases): 182 pass at the head and at the base, the same three optimizer cases (hjk, nmk, mads) fail on both; mv/slope/GEN gap 5.5e-10 at the base, 1.7e-13 at the head.
- E2b package values (planning/w5/py-merge-p100-20dec/scripts/e2b_remeasure.sh): byte-identical to those of the p100 merge head.
- Focused pytest set (21 files): 3 failed, 479 passed, 2 skipped, 8 xfailed. The 3 failures also fail on the base source (pf.mv.gamma2 strict XPASS; mv.test.knha passes alone, warning dedup order; mv2.method.ml). Two files cannot be collected: fixture oracle_tr/Missing_plot_methods_and_plot_family_exports.json is missing. New tests: 17 pass; 14 of them fail on the base source.
- py-cov-20dec xfail markers (leave1out_cluster_na, leave1out_cluster_none): not present in this tree, nothing to remove.

## Docs

Record docs-port/records/fresh/record-p100-profile2.json (groups profile2_profile_mv, _parallel, _plot, counted for profile). New check_pp2.py (run by check.py after check_na.py; pins in pp2_pins_20dec.json) answers the claims the pinned check_p100.py / check_e2b.py raise for a new record and new source: the BLAS counts (18 p100 records), the source-diff allowance (third pinned allowance pp2_srcdiff_pins_20dec.json, also read by check.py's _e2_diff_ok), the Mac-only tables. Removal controls run: without the srcdiff pins 8 claims; without the opt-out table 8 claims. Build: check exits 0, claim and count problems 0, exports 297, Measured 297, broken internal links 0.

## Not covered

gamma2 / phi profiles (rma.mv with struct on inner and outer), a user cluster `cl`, platforms other than macOS arm64, the full pytest suite. The ranef path (tr_other_rma_mv_extractor_diagnostic_methods.py, `Z1 @ Gm @ Z1.T`) still uses NumPy's order; not changed, not measured here.

Commit trailer: Co-Authored-By: Claude Opus 5.5 (the model of this lane), not the Sonnet line of LANE-RULES-p100.md.
