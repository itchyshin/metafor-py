# hettest: R1 set-aside evidence (13 December 2026)

Covering records and failing cases (from gen.ASSIGN / FRESH of the Python worktree docs-port):

| record | cases | matched | failing ids listed | tolerance recorded | count issues |
|---|---|---|---|---|---|
| biasall_hettest | 195 | 193 | 2 | yes | none |
| bias_hettest | 52 | 52 | 0 | yes | none |
| iprint_hettest | 3 | 3 | 0 | yes | none |

| record | case | rule | elements failing | min move/gap | R NA seeds | boundary | basis |
|---|---|---|---|---|---|---|---|
| biasall_hettest | uk2_REML/hettest/boot=False | R1 | 2 (NA-type 2) | NA | 12 | no | NA flip of R at the failing element(s) |
| biasall_hettest | uk2_REML/hettest/boot=False,test=wald | R1 | 2 (NA-type 2) | NA | 10 | no | NA flip of R at the failing element(s) |

Cases: 2 failing, 2 set aside, 0 not covered. Name qualifies for Measured (all failing cases covered, tolerance recorded, counts reconciled): YES.
