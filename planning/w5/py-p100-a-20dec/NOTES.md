# py-p100-a, lanes P1 to P4 (20 December 2026)

Source: export of 4465222c (`py-int-19dec` plus test files). Stored R results, tolerances and comparers unchanged. No `src/` change. No push.

## Dry run of the labels (throwaway copy; `dry.py`, `dump2.py`)

All 297 names read Measured or Measured with set-asides, and no other name changes, with these conditions:

1. The new records are wired (`docs-port/records/p100/rerun/`), with the harness rows overlaid as E2 did.
2. The three `setaside_*p100*.json` wire files with rules are loaded.
3. For wp5, keep the E2 record's export name `summary_rma` (the lane's `make_record.py` writes `summary`); otherwise `summary_rma` drops to not verified.
4. `rma` and `rma_uni` rest on one R1 entry that no longer holds (below). Retiring it gives 295.

| Name | What closes it |
|---|---|
| addpoly | shade rounding case now matches |
| permutest | 18 of 18 |
| predict | predict/vcov harness copy; three CM.EL pcT rows (R2) |
| profile | the four `cl` rows, new comparison (`records/setaside-evidence-p100/profile-cl`); the plan's stale-sentence reading was wrong |
| rma, rma_uni | `r2i` vi0 harness copy; `optimizer=nlm` now matches; **uobyqa fails R1** |
| rma_glmm | eight BCG CM.EL cases (R2, ruling Q5) |
| robust | two CR2 cases (R1, element by element); clubSandwich rows |
| summary, vcov | CM.EL pcT (R2) |

## Open

- `ls/bcg/optimizer=uobyqa`: R moves 0.46 of the gap (2.38 on 14 December). The port's end point moved by about 4e-7 since then. The old `setaside_wire.json` entry still covers it, so `gen.py` would read Measured: retire it (`setaside_supersede_p100.json`) or diagnose the port.
- New difference in the R-containers lane: `NA/na/print:as_character`, R prints `NA`, port prints `NaN` (1081 of 1088; 1082 before). Not fixed. No label depends on it.
- The rc and ma records are not in final shape: rc's `classify.py` stops on the new case (compare-details only); ma's group names need the `_r14` renaming at wiring.
- `gen.py` has no reader for the p100 files; integrator only.

## Harness repairs made for the rerun (`fix.sh`, `setup.sh`)

Missing side files copied (first-compare folders, exact-inputs JSON); influence run in the ruled exact-input mode; bias runner of 15 December; `mvranef` rows with the L1 encoder; `ln` reporter text with the lane folder path substituted; escalc with the estmeansd add-on on the path; gosh `cl` row rerun and overlaid.

## Not checked

Full test suite (no source change), Totoro, the pages themselves (`gen.py` not regenerated), rma_mv optimiser rows beyond the 14 dfoptim ones, no second-model review of the CM.EL wiring.
