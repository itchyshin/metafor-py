# anova: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| fits_uni_m_anova | 16 | 15 | 1 | yes | none |
| fits_ls_m_anova | 3 | 2 | 1 | yes | none |
| pc_anova_fresh | 176 | 173 | 3 | yes | none |
| argsweep_anova_fresh | 11 | 9 | 2 | yes | none |
| meth_anova | 50 | 50 | 0 | yes | none |
| meth_mv_anova | 9 | 9 | 0 | yes | none |
| meth_glmm_anova | 6 | 6 | 0 | yes | none |
| fits_sel_m_anova | 1 | 1 | 0 | yes | none |
| fits_mv_m_anova | 7 | 7 | 0 | yes | none |
| fits_glmm_m_anova | 2 | 2 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| fits_uni_m_anova | anova/att-ls | noise | 2 (NA-type 0) | 33.9 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 33.9), interior fit, R never NA |
| fits_ls_m_anova | lsanova/bcg-att | noise | 1 (NA-type 0) | 1.81 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.81), interior fit, R never NA |
| pc_anova_fresh | l_1/anova/att2 | R1 | 2 (NA-type 2) | NA | 7 | yes | NA flip of R at the failing element(s); fit at a parameter bound / degenerate fit |
| pc_anova_fresh | l_1/anova/Z | R1 | 5 (NA-type 5) | NA | 7 | yes | NA flip of R at the failing element(s); fit at a parameter bound / degenerate fit |
| pc_anova_fresh | l_3/anova/att2 | R1 | 2 (NA-type 2) | NA | 11 | yes | NA flip of R at the failing element(s); fit at a parameter bound / degenerate fit |
| argsweep_anova_fresh | anova.rma/ls/att | noise | 1 (NA-type 0) | 1.75 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.75), interior fit, R never NA |
| argsweep_anova_fresh | anova.rma/ls/Z | noise | 6 (NA-type 0) | 1.76 | 0 | no | R moves by at least the gap at every failing element (smallest move/gap 1.76), interior fit, R never NA |

Cases: 7 failing, 7 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
