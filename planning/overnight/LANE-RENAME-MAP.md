# Lane name rename map (Python)

Old lane-prefixed name to plain topic name, applied across src, tests, docs-port, tools, parity, examples and the shared plot scripts. Module names that equal an exported function name (influence, profile, selmodel, matreg, robust, cumul, forest) were avoided so `metafor.<name>` stays the function.

Mapping count: 127 entries.


## Package modules (src/metafor) (35)

| old name | new name |
|---|---|
| `w2_confint_ls` | `confint_ls_methods` |
| `w2_formula` | `formula_utils` |
| `w2_print` | `print_rma` |
| `w2_util` | `rma_util` |
| `w3_addpoly` | `addpoly_plot` |
| `w3_baujat` | `baujat_plot` |
| `w3_cumul` | `cumul_plot` |
| `w3_forest` | `forest_plot` |
| `w3_funnel` | `funnel_plot` |
| `w3_gosh` | `gosh_plot` |
| `w3_infl` | `influence_plot` |
| `w3_labbe` | `labbe_plot` |
| `w3_llplot` | `likelihood_plot` |
| `w3_plot_rma` | `rma_plot` |
| `w3_profile` | `profile_plot` |
| `w3_qqnorm` | `qqnorm_plot` |
| `w3_radial` | `radial_plot` |
| `w3_regplot` | `regression_plot` |
| `w3_render` | `plot_render` |
| `w3_rfun` | `r_graphics_funs` |
| `w3_trace` | `plot_trace` |
| `w4_bias` | `bias_tests` |
| `w4_influence` | `influence_diagnostics` |
| `w4_permutest_ls` | `permutest_location_scale` |
| `w4_profile_ls` | `profile_ls_methods` |
| `w4_profile_sel` | `profile_sel_methods` |
| `w4_profile` | `profile_likelihood` |
| `w4_robust` | `robust_methods` |
| `w4_rrng` | `r_rng` |
| `w4_selmodel` | `selmodel_methods` |
| `w5_matreg` | `matreg_fit` |
| `w6_data` | `datasets` |
| `w6_glmm_cm` | `glmm_cm` |
| `w6_glmm_methods` | `glmm_methods` |
| `w6_util` | `mf_options` |

## Test files and test helpers (33)

| old name | new name |
|---|---|
| `test_w1_escalc_methods` | `test_escalc_methods` |
| `test_w1_escalc` | `test_escalc_core` |
| `test_w1_helpers` | `test_helpers` |
| `test_w1_import` | `test_import` |
| `test_w1_reshape` | `test_reshape` |
| `test_w1_rtet` | `test_rtet` |
| `test_w2_genqm` | `test_genqm` |
| `test_w2_methods` | `test_uni_methods` |
| `test_w2_mhpeto` | `test_mh_peto` |
| `test_w2_print` | `test_print_rma` |
| `test_w2_rma` | `test_rma_uni` |
| `test_w3_a` | `test_plots_radial_labbe` |
| `test_w3_b` | `test_plots_addpoly_gosh` |
| `test_w3_c` | `test_plots_forest_funnel` |
| `test_w4_bias` | `test_bias_tests` |
| `test_w4_influence` | `test_influence_diagnostics` |
| `test_w4_mhpeto_public` | `test_mh_peto_public` |
| `test_w4_permutest` | `test_permutest` |
| `test_w4_profile_ls_sel` | `test_profile_ls_sel` |
| `test_w4_profile` | `test_profile_likelihood` |
| `test_w4_robust` | `test_robust_methods` |
| `test_w4_selmodel` | `test_selmodel_methods` |
| `test_w5_matreg` | `test_matreg_fit` |
| `test_w5_mv` | `test_rma_mv_fit` |
| `test_w5_vcalc` | `test_vcalc` |
| `test_w6_cmp` | `test_glmm_cmp` |
| `test_w6_data` | `test_datasets` |
| `test_w6_glmm` | `test_glmm` |
| `test_w6_methods` | `test_glmm_methods` |
| `test_w6_util` | `test_mf_options` |
| `w2_common` | `oracle_common` |
| `w3_cmp` | `plot_compare` |
| `w3_figs` | `plot_figs` |

## Test data files and constants (7)

| old name | new name |
|---|---|
| `w5_mv_tol_overrides` | `rma_mv_tol_overrides` |
| `w6_known_gaps` | `glmm_known_gaps` |
| `w6_tol_glmm` | `glmm_tol` |
| `W2_ORACLE_DIR` | `ORACLE_DIR` |
| `W2DIR` | `ORACLE_DIR` |
| `W2_TOL` | `ORACLE_TOL` |
| `W6_TOL` | `GLMM_TOL` |

## Functions, classes and private helpers (21)

| old name | new name |
|---|---|
| `_w2um_klass` | `_uni_klass` |
| `_w2um` | `_uni_methods_mod` |
| `use_w2` | `use_uni_methods` |
| `_w4_weights` | `_influence_weights` |
| `_w4_format` | `_bias_format` |
| `_w4_repr_base` | `_bias_repr_base` |
| `_w4_str` | `_bias_str` |
| `_w3_usr` | `_plot_usr` |
| `_w3_axis` | `_plot_axis` |
| `_w3_ticks` | `_plot_ticks` |
| `_W3_RE` | `_PLOT_RE` |
| `_w6g` | `_glmm_mod` |
| `W4Result` | `BiasResult` |
| `robust_w4` | `robust_rma` |
| `rma_mh_w4` | `rma_mh_stored` |
| `rma_peto_w4` | `rma_peto_stored` |
| `subset_w4` | `subset_stored` |
| `measure_w4` | `measure_stored` |
| `cumul_w3` | `cumul_plot_data` |
| `w1_spec` | `has_w1` |
| `w2_spec` | `has_w2` |

## Repository-root provenance and export files (31)

| old name | new name |
|---|---|
| `PROVENANCE-W1-escalc-methods` | `PROVENANCE-escalc-methods` |
| `PROVENANCE-W1-escalc` | `PROVENANCE-escalc` |
| `PROVENANCE-W1-helpers` | `PROVENANCE-helpers` |
| `PROVENANCE-W1-reshape` | `PROVENANCE-reshape` |
| `PROVENANCE-W2-methods` | `PROVENANCE-uni-methods` |
| `PROVENANCE-W2-mhpeto` | `PROVENANCE-mh-peto` |
| `PROVENANCE-W2-print` | `PROVENANCE-print-rma` |
| `PROVENANCE-W2-rma` | `PROVENANCE-rma-uni` |
| `PROVENANCE-W3-A` | `PROVENANCE-plots-radial-labbe` |
| `PROVENANCE-W3-B` | `PROVENANCE-plots-addpoly-gosh` |
| `PROVENANCE-W3-C` | `PROVENANCE-plots-forest-funnel` |
| `PROVENANCE-W4-bias` | `PROVENANCE-bias-tests` |
| `PROVENANCE-W4-influence` | `PROVENANCE-influence-diagnostics` |
| `PROVENANCE-W4-robust` | `PROVENANCE-robust-methods` |
| `PROVENANCE-W4-selmodel` | `PROVENANCE-selmodel-methods` |
| `PROVENANCE-W5-mv` | `PROVENANCE-rma-mv` |
| `PROVENANCE-W5-vcalc-matreg` | `PROVENANCE-vcalc-matreg` |
| `PROVENANCE-W6-python` | `PROVENANCE-glmm-utilities` |
| `W1-EXPORTS-escalc-methods` | `EXPORTS-escalc-methods` |
| `W1-EXPORTS-escalc` | `EXPORTS-escalc` |
| `W1-EXPORTS-helpers` | `EXPORTS-helpers` |
| `W1-EXPORTS-reshape` | `EXPORTS-reshape` |
| `W2-EXPORTS-uni` | `EXPORTS-uni` |
| `W3-EXPORTS-plots` | `EXPORTS-plots` |
| `W4-EXPORTS-bias` | `EXPORTS-bias` |
| `W4-EXPORTS-influence` | `EXPORTS-influence` |
| `W4-EXPORTS-robust` | `EXPORTS-robust` |
| `W4-EXPORTS-selmodel` | `EXPORTS-selmodel` |
| `W5-EXPORTS-mv` | `EXPORTS-mv` |
| `W5-EXPORTS-vcalc-matreg` | `EXPORTS-vcalc-matreg` |
| `W6-EXPORTS-python` | `EXPORTS-glmm-utilities` |

Also renamed, not in the table: the local alias `w4` (a module alias in four test files) became `mod`; `_w4` (module alias in tr_other_rma_mv_extractor_diagnostic_methods.py) became `_infl`; `test_w4_case` became `test_influence_case`.

## Not changed
- NotImplementedInPort, the tests/port and docs-port directory names, runtime strings containing "not ported" or "is ported for", and the weight-sum variables W1 to W4 in bias_tests.py and rma_uni.py.
- `w1` and `w2` as argument names of vcalc (real R arguments).
- Julia names that appear in Python-side files (test/port/runtests_w*.jl, src/port/w*.jl, PROVENANCE-W6-julia.md, W4Influence and similar): the Julia lane renames those.
- The external oracle directories planning/w1 to planning/w6 in the Dropbox checkout (outside this worktree); tests still open files there.
- Internal evidence labels in docs-port/gen.py ("W2" to "W6" keys, strings quoting lines of the project report files); they never reach the built site.

