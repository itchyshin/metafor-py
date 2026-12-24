# as_data_frame_list_confint: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_as_data_frame_list_confint | 22 | 14 | 8 | yes | none |
| wp5_df_list_confint | 2 | 2 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_as_data_frame_list_confint | ls10_wp5/confint/default/as.data.frame | R1 | 6 (NA-type 0) | 3.4 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.4 |
| asdfse_as_data_frame_list_confint | ls10_slab/confint/default/as.data.frame | R1 | 6 (NA-type 0) | 3.4 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 3.4 |
| asdfse_as_data_frame_list_confint | ls16_a/confint/default/as.data.frame | R1 | 2 (NA-type 0) | 1.01 | 1 | no | R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_as_data_frame_list_confint | ls16_ML/confint/default/as.data.frame | R1 | 10 (NA-type 0) | 2.07 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.07 |
| asdfse_as_data_frame_list_confint | ls16NA/confint/default/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame_list_confint | ls16NA_excl/confint/default/as.data.frame | R1 | 2 (NA-type 2) | NA | 4 | no | NA flip of R at the failing element(s) |
| asdfse_as_data_frame_list_confint | lsk3/confint/default/as.data.frame | R1 | 12 (NA-type 0) | 2.24 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 2.24 |
| asdfse_as_data_frame_list_confint | lszh/confint/default/as.data.frame | R1 | 10 (NA-type 0) | 5.05 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.05 |

Cases: 8 failing, 8 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
