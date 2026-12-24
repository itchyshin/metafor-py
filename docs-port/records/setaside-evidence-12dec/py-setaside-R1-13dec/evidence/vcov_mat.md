# vcov_mat: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| asdfse_vcov_mat | 404 | 383 | 21 | yes | none |
| wp5_vcov_mat | 11 | 11 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| asdfse_vcov_mat | ls10_wp5/vcov/fixed | R1 | 4 (NA-type 0) | 3.11 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.11 |
| asdfse_vcov_mat | ls10_wp5/vcov/alpha | R1 | 4 (NA-type 0) | 3.11 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.11 |
| asdfse_vcov_mat | ls10_slab/vcov/fixed | R1 | 4 (NA-type 0) | 3.11 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.11 |
| asdfse_vcov_mat | ls10_slab/vcov/alpha | R1 | 4 (NA-type 0) | 3.11 | 6 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 3.11 |
| asdfse_vcov_mat | ls16_b/vcov/fixed | noise | 4 (NA-type 0) | 5.81 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 5.81), interior fit, R never NA |
| asdfse_vcov_mat | ls16_b/vcov/alpha | noise | 4 (NA-type 0) | 5.81 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 5.81), interior fit, R never NA |
| asdfse_vcov_mat | ls16_ML/vcov/fixed | R1 | 4 (NA-type 0) | 1.01 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_vcov_mat | ls16_ML/vcov/alpha | R1 | 4 (NA-type 0) | 1.01 | 1 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.01 |
| asdfse_vcov_mat | lsk3/vcov/fixed | R1 | 4 (NA-type 0) | 4.73 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.73 |
| asdfse_vcov_mat | lsk3/vcov/alpha | R1 | 4 (NA-type 0) | 4.73 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.73 |
| asdfse_vcov_mat | lszh/vcov/fixed | R1 | 4 (NA-type 0) | 1.02 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.02 |
| asdfse_vcov_mat | lszh/vcov/alpha | R1 | 4 (NA-type 0) | 1.02 | 8 | yes | fit at a parameter bound / degenerate fit; R turns NA in some seeds; smallest move/gap 1.02 |
| asdfse_vcov_mat | sel_beta/vcov/fixed | R1 | 5 (NA-type 0) | 5.49 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.49 |
| asdfse_vcov_mat | sel_beta/vcov/fitted | R1 | 256 (NA-type 0) | 5.5 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.5 |
| asdfse_vcov_mat | sel_beta/vcov/delta | R1 | 4 (NA-type 0) | 5.49 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 5.49 |
| asdfse_vcov_mat | sel_power_m1/vcov/fixed | R1 | 5 (NA-type 0) | 6.01 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.01 |
| asdfse_vcov_mat | sel_power_m1/vcov/fitted | R1 | 256 (NA-type 0) | 6.01 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.01 |
| asdfse_vcov_mat | sel_power_m1/vcov/delta | R1 | 1 (NA-type 0) | 6.01 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 6.01 |
| asdfse_vcov_mat | selNA_logistic/vcov/fixed | R1 | 2 (NA-type 0) | 4.6 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.6 |
| asdfse_vcov_mat | selNA_logistic/vcov/fitted | R1 | 225 (NA-type 0) | 4.6 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.6 |
| asdfse_vcov_mat | selNA_logistic/vcov/delta | R1 | 1 (NA-type 0) | 4.6 | 0 | yes | fit at a parameter bound / degenerate fit; smallest move/gap 4.6 |

Cases: 21 failing, 21 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
