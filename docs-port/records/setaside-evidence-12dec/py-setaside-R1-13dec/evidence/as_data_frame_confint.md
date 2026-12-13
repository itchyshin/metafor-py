# as_data_frame_confint: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_as_data_frame_confint | 207 | 198 | 9 | yes | none |
| wp5_df_confint | 4 | 4 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_as_data_frame_confint | ls16_a/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 0) | 1.01 | 1 | no | R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_as_data_frame_confint | ls16_ML/confint/alpha=1/as.data.frame | R1 | 4 (NA-type 0) | 2.07 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.07 |
| asdfse_as_data_frame_confint | ls16NA/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame_confint | ls16NA_excl/confint/alpha=1/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame_confint | lsk3/confint/alpha=1/as.data.frame | R1 | 6 (NA-type 0) | 2.24 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.24 |
| asdfse_as_data_frame_confint | lszh/confint/alpha=1/as.data.frame | R1 | 4 (NA-type 0) | 5.09 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.09 |
| asdfse_as_data_frame_confint | sel_beta/confint/fixed=True/as.data.frame | R1 | 4 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame_confint | sel_power_m1/confint/fixed=True/as.data.frame | R1 | 8 (NA-type 0) | 6.02 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.02 |
| asdfse_as_data_frame_confint | selNA_logistic/confint/fixed=True/as.data.frame | R1 | 4 (NA-type 0) | 4.39 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.39 |

Cases: 9 failing, 9 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
