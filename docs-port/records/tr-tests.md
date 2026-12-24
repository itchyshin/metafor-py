# R-oracle tests of the translation groups (tr_*), run for the documentation build

Command: PYTHONPATH=src python -m pytest -q --continue-on-collection-errors tests/port/test_tr_<group>.py (one run, 2026-11-28, Python worktree).
Each test compares Python output with a stored R metafor 5.3-4 oracle file (tests/port/oracle_tr/*.json, simulated data). One test can compare many R values, so the counts are tests, not R values.

| group module | test file | tests | passed | failed | skipped | names |
|---|---|---|---|---|---|---|
| tr_contrast_pair_vector_matrix_helpers | test_tr_contrast_pair_vector_matrix_helpers.py | 1 tests | 1 passed | 0 failed | 0 skipped | contrmat, pairmat, vec2mat, cmicalc |
| tr_deltamethod_and_se_generics | test_tr_deltamethod_and_se_generics.py | 4 tests | 2 passed | 2 failed | 0 skipped | deltamethod, DeltaMethod, coef_deltamethod, vcov_deltamethod, render_deltamethod, print_deltamethod, se, se_default, se_rma |
| tr_rma_model_object_utilities | test_tr_rma_model_object_utilities.py | 94 tests | 94 passed | 0 failed | 0 skipped | formula_rma, model_matrix_rma, update_rma, simulate_rma, update_formula, deparse_formula, fit_call, RmaCall, rnorm |
| tr_list_rma_vcovmat | test_tr_list_rma_vcovmat.py | 1 tests | 1 passed | 0 failed | 0 skipped | subset_list_rma, set_list_rma, head_list_rma, tail_list_rma, as_data_frame_list_rma, as_matrix_list_rma, as_vcovmat, vcov_mat, subset_vcovmat, format_vcovmat, as_data_frame_anova, as_data_frame_list_anova, format_list_anova, print_list_anova, as_data_frame_confint, as_data_frame_list_confint, as_data_frame_vif, as_data_frame, as_matrix |
| tr_matreg_methods | test_tr_matreg_methods.py | 27 tests | 27 passed | 0 failed | 0 skipped | summary_matreg, format_matreg, format_summary_matreg, print_matreg, confint_matreg, format_confint_matreg, print_confint_matreg, predict_matreg, format_predict_matreg, print_predict_matreg, SummaryMatreg, ConfintMatreg, PredictMatreg |
| tr_print_rma_mv | test_tr_print_rma_mv.py | 85 tests | 84 passed | 0 failed | 1 skipped | render_rma_mv, render_summary_rma_mv, abbreviate |
| tr_confint_rma_mv | test_tr_confint_rma_mv.py | 2 tests | 2 passed | 0 failed | 0 skipped | confint_rma_mv, ConfintMvError |
| tr_other_rma_mv_extractor_diagnostic_methods | test_tr_other_rma_mv_extractor_diagnostic_methods.py | 5 tests | 5 passed | 0 failed | 0 skipped | ranef_mv, weights_mv, residuals_mv, anova_mv, cooks_distance_mv, dfbetas_mv |
| tr_r_style_printing_of_bias_heterogeneity_influence_results | test_tr_R_style_printing_of_bias_heterogeneity_influence_results.py | 61 tests | 60 passed | 0 failed | 1 skipped | render_fsn, render_regtest, render_ranktest, render_tes, render_hc, render_hettest, render_vif, render_infl, render_bias_result |
| tr_print_permutest_gosh_profile_selmodel | test_tr_print_permutest_gosh_profile_selmodel.py | 1 tests | 1 passed | 0 failed | 0 skipped | render_permutest, render_gosh, render_profile, render_selmodel, format_real |
| tr_selmodel_confint_plot | test_tr_selmodel_confint_plot.py | 44 tests | 42 passed | 2 failed | 0 skipped | confint_selmodel, plot_selmodel, SelmodelCIError |
| tr_missing_plot_methods | test_tr_missing_plot_methods.py | not run | - | - | - | plot_permutest, plot_vif, points_regplot, plot_rma_mv, plot_rma_glmm, qqnorm_rma_mv, qqnorm_rma_glmm |

Not run: test_tr_missing_plot_methods.py imports matplotlib, which the interpreter that built this site does not have, so the plot-method group has no result here (NOT VERIFIED).
