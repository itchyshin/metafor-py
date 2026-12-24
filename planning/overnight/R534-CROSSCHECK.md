# R 5.3-4 oracle cross-check (2026-11-28)

"R 5.3-4" below means metafor 5.3-4 from the private library `/Users/z3437171/metafor-work/Rlib-5.3-4` (R 4.6.0). "R 5.0-1" means the existing oracles from the system metafor 5.0-1. The system library was not touched.

## What was done

- For each `tests/port/oracle_r50/make_<name>.R`, a copy `make_<name>_r534.R` was made. It puts the private library first in `.libPaths()`, stops unless `packageVersion("metafor") == "5.3.4"` and the package loads from the private library, labels the run "R 5.3-4 cross-check", and writes `<name>_r534.json` beside it. All six were run; scripts and JSON were copied to `Metafor.jl-m2/test/port/oracle_r50/`.
- Version fields: every `_r534.json` records metafor 5.3.4 (`metafor_version`, or `r_version` where the original script stored the metafor version there: conv_fivenum_helper and containers_result_types). Where the original `r_version` field holds the R version string, it still says R 4.6.0. I did not overwrite it with "5.3-4", because that would be false. This is my reading of "r_version must be 5.3-4".
- Tests: in the 6 Python `test_r50_*.py` files and the 6 Julia `runtests_r50_*.jl` files, only the oracle file name changed, to `<name>` + `METAFOR_ORACLE_SUFFIX` (default `""`) + `.json`. Default behaviour is unchanged. No tolerance or assertion was edited. `test_r50_rmamv_stored_fields.py` reads no JSON; it was run as is.
- Python was run with `PYTHONPATH=src`, because the default `import metafor` resolves to a different checkout in `/private/tmp`.

## Numeric diff, R 5.0-1 vs R 5.3-4 JSON

Every number and string was compared, ignoring the version/label fields.

| Oracle | Differences |
|---|---|
| containers_result_types | none (bit-identical) |
| conv_fivenum_helper | none |
| design_matrix_and_reporter_text | 1 string only: the version line in `reporter_rmd.intercept_only` ("version 5.0.1" vs "5.3.4"); no numeric difference |
| escalc_container_helpers | none |
| fit_statistics | none |
| r_style_frame_and_vector_containers | none |

No function's numeric output differs between 5.0-1 and 5.3-4 on these inputs.

## Test results (identical under both oracles)

| Family | Python R 5.0-1 / R 5.3-4 | Julia R 5.0-1 / R 5.3-4 |
|---|---|---|
| containers_result_types | 122 pass, 14 fail / same | 14 pass, 2 fail / same |
| conv_fivenum_helper | 14/14 / same | 24/24 / same |
| design_matrix_and_reporter_text | 8/8 / same | 1/1 / same |
| escalc_container_helpers | 11/11 / same | 36/36 / same |
| fit_statistics | 72 pass, 1 fail (rma_mv_ML.fitted, rel gap 2.9e-08) / same | 10 pass, 1 fail / same |
| r_style_frame_and_vector_containers | 17 pass, 5 fail / same | 86/86 / same |
| rmamv_stored_fields (no JSON) | 6/6 / same | n/a |

**No case passes on R 5.0-1 and fails on R 5.3-4.** All failures existed before this check; they are port gaps, not version drift. Logs (with timings and the RNG seed lines removed) are identical between the two runs.

Logs: `/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/r534/` (`py_*` and `jl_*`, `_r501` / `_r534`).

Run with the R 5.3-4 oracle: `METAFOR_ORACLE_SUFFIX=_r534 PYTHONPATH=src python3 tests/port/test_r50_<name>.py`; `METAFOR_ORACLE_SUFFIX=_r534 julia --project=test/port test/port/runtests_r50_<name>.jl`.

Nothing was committed, pushed or deleted.
