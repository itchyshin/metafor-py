# as_data_frame: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_as_data_frame | 686 | 651 | 35 | yes | none |
| wp5_df_list_rma | 7 | 7 | 0 | yes | none |
| wp5_df_anova | 5 | 5 | 0 | yes | none |
| wp5_df_list_anova | 2 | 2 | 0 | yes | none |
| wp5_df_confint | 4 | 4 | 0 | yes | none |
| wp5_df_vif | 3 | 3 | 0 | yes | none |
| wp5_df_list_confint | 2 | 2 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_as_data_frame | ls10_wp5/confint/default/as.data.frame | R1 | 6 (NA-type 0) | 3.4 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.4 |
| asdfse_as_data_frame | ls10_wp5/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 5.91 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 5.91 |
| asdfse_as_data_frame | ls10_wp5/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 3.4 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.4 |
| asdfse_as_data_frame | ls10_slab/confint/default/as.data.frame | R1 | 6 (NA-type 0) | 3.4 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.4 |
| asdfse_as_data_frame | ls10_slab/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 5.91 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 5.91 |
| asdfse_as_data_frame | ls10_slab/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 3.4 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.4 |
| asdfse_as_data_frame | ls16_a/confint/default/as.data.frame | R1 | 2 (NA-type 0) | 1.01 | 1 | no | R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_as_data_frame | ls16_a/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 0) | 1.01 | 1 | no | R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_as_data_frame | ls16_ML/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 5.17 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.17 |
| asdfse_as_data_frame | ls16_ML/confint/default/as.data.frame | R1 | 10 (NA-type 0) | 2.07 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.07 |
| asdfse_as_data_frame | ls16_ML/confint/alpha=1/as.data.frame | R1 | 4 (NA-type 0) | 2.07 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.07 |
| asdfse_as_data_frame | ls16_ML/anova/att=2/as.data.frame | R1 | 4 (NA-type 0) | 1.15 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.15 |
| asdfse_as_data_frame | ls16_ML/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.03 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.03 |
| asdfse_as_data_frame | ls16NA/confint/default/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame | ls16NA/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame | ls16NA_excl/confint/default/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame | ls16NA_excl/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame | lsk3/confint/default/as.data.frame | R1 | 12 (NA-type 0) | 2.24 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.24 |
| asdfse_as_data_frame | lsk3/confint/alpha=1/as.data.frame | R1 | 6 (NA-type 0) | 2.24 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.24 |
| asdfse_as_data_frame | lsk3/anova/att=2/as.data.frame | R1 | 4 (NA-type 0) | 1.51 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 1.51 |
| asdfse_as_data_frame | lsk3/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.81 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 1.81 |
| asdfse_as_data_frame | lszh/confint/default/as.data.frame | R1 | 10 (NA-type 0) | 5.05 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.05 |
| asdfse_as_data_frame | lszh/confint/alpha=1/as.data.frame | R1 | 4 (NA-type 0) | 5.09 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.09 |
| asdfse_as_data_frame | lszh/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 1.12 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.12 |
| asdfse_as_data_frame | lszh/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.04 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.04 |
| asdfse_as_data_frame | sel_beta/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame | sel_beta/confint/fixed=True/as.data.frame | R1 | 4 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame | sel_beta/anova/default/as.data.frame | R1 | 2 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame | sel_power_m1/predict/default/as.data.frame | R1 | 160 (NA-type 0) | 6.01 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.01 |
| asdfse_as_data_frame | sel_power_m1/confint/fixed=True/as.data.frame | R1 | 8 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame | sel_power_m1/anova/default/as.data.frame | R1 | 4 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame | sel_power_m1/anova/btt=2/as.data.frame | R1 | 4 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame | selNA_logistic/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 4.39 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.39 |
| asdfse_as_data_frame | selNA_logistic/confint/fixed=True/as.data.frame | R1 | 4 (NA-type 0) | 4.39 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.39 |
| asdfse_as_data_frame | selNA_logistic/anova/default/as.data.frame | R1 | 4 (NA-type 0) | 3.85 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.85 |

Cases: 35 failing, 35 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
