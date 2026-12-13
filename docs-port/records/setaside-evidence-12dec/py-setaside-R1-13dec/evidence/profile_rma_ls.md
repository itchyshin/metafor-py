# profile_rma_ls: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| profile_ls | 10 | 7 | 3 | yes | none |
| fits_ls_m_profile | 1 | 0 | 1 | yes | none |
| profmat_profile_rma_ls | 21 | 14 | 7 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| profile_ls | profile|ls/bcg-scale-ablat/alpha=2 | noise | 28 (NA-type 0) | 33.8 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 33.8), interior fit, R never NA |
| profile_ls | profile|ls/bcg-mods-scale/alpha=1 | noise | 33 (NA-type 0) | 1.8 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.8), interior fit, R never NA |
| profile_ls | profile|ls/bcg-mods-scale/alpha=2 | noise | 44 (NA-type 0) | 1.81 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.81), interior fit, R never NA |
| fits_ls_m_profile | lsprofile/bcg-alpha1 | noise | 14 (NA-type 0) | 1.8 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.8), interior fit, R never NA |
| profmat_profile_rma_ls | pls/bcg-scale-ablatc/alpha=2 | noise | 50 (NA-type 0) | 2.42 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 2.42), interior fit, R never NA |
| profmat_profile_rma_ls | pls/bcg-mods-scale/alpha=1 | noise | 59 (NA-type 0) | 1.34 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.34), interior fit, R never NA |
| profmat_profile_rma_ls | pls/bcg-mods-scale/alpha=2 | noise | 73 (NA-type 0) | 1.34 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.34), interior fit, R never NA |
| profmat_profile_rma_ls | pls/bcg-scale-ablatc-ML/alpha=2 | noise | 1 (NA-type 0) | 5.1 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 5.1), interior fit, R never NA |
| profmat_profile_rma_ls | pls/hom-scale-x/alpha=1 | R1 | 23 (NA-type 12) | 2.4 | 13 | yes | NA flip of R at the failing element(s); fit at a parameter bound / degenerate fit; smallest move/gap 2.4 |
| profmat_profile_rma_ls | pls/bcg-scale-ablatc/all-steps5 | noise | 20 (NA-type 0) | 2.42 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 2.42), interior fit, R never NA |
| profmat_profile_rma_ls | pls/bcg-scale-ablatc/direct-call | noise | 20 (NA-type 0) | 2.42 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 2.42), interior fit, R never NA |

Cases: 11 failing, 11 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
