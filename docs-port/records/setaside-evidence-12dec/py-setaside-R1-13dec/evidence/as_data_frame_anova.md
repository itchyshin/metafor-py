# as_data_frame_anova: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_as_data_frame_anova | 141 | 127 | 14 | yes | none |
| wp5_df_anova | 5 | 5 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_as_data_frame_anova | ls10_wp5/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 5.91 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 5.91 |
| asdfse_as_data_frame_anova | ls10_wp5/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 3.4 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.4 |
| asdfse_as_data_frame_anova | ls10_slab/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 5.91 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 5.91 |
| asdfse_as_data_frame_anova | ls10_slab/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 3.4 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.4 |
| asdfse_as_data_frame_anova | ls16_ML/anova/att=2/as.data.frame | R1 | 4 (NA-type 0) | 1.15 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.15 |
| asdfse_as_data_frame_anova | ls16_ML/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.03 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.03 |
| asdfse_as_data_frame_anova | lsk3/anova/att=2/as.data.frame | R1 | 4 (NA-type 0) | 1.51 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 1.51 |
| asdfse_as_data_frame_anova | lsk3/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.81 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 1.81 |
| asdfse_as_data_frame_anova | lszh/anova/att=2/as.data.frame | R1 | 2 (NA-type 0) | 1.12 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.12 |
| asdfse_as_data_frame_anova | lszh/anova/Z=(0_1)/as.data.frame | R1 | 8 (NA-type 0) | 1.04 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.04 |
| asdfse_as_data_frame_anova | sel_beta/anova/default/as.data.frame | R1 | 2 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame_anova | sel_power_m1/anova/default/as.data.frame | R1 | 4 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame_anova | sel_power_m1/anova/btt=2/as.data.frame | R1 | 4 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame_anova | selNA_logistic/anova/default/as.data.frame | R1 | 4 (NA-type 0) | 3.85 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.85 |

Cases: 14 failing, 14 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
