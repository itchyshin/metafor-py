# as_data_frame_list_rma: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_as_data_frame_list_rma | 256 | 252 | 4 | yes | none |
| wp5_df_list_rma | 7 | 7 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_as_data_frame_list_rma | ls16_ML/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 5.17 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.17 |
| asdfse_as_data_frame_list_rma | sel_beta/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_as_data_frame_list_rma | sel_power_m1/predict/default/as.data.frame | R1 | 160 (NA-type 0) | 6.01 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.01 |
| asdfse_as_data_frame_list_rma | selNA_logistic/predict/default/as.data.frame | R1 | 10 (NA-type 0) | 4.39 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.39 |

Cases: 4 failing, 4 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
