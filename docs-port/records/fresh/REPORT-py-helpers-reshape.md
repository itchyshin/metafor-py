# Report: Python, helpers and reshape, fresh comparison with R 5.3-4 (3 December 2026)

Lane folder: `planning/w5/py-helpers-reshape/`. R: 4.6.0, metafor 5.3.4 from `/Users/z3437171/metafor-work/Rlib-5.3-4` (every R script asserts the version). Nothing committed, no generator, docs-port or `src/` file touched, old records untouched.

## Result

2,430 R cases, 2,430 passes, 0 failures, 0 skipped. 2,430 = 1,694 (part A) + 736 (part B). No discrepancy with R was found in these groups.

| record key (proposed) | names | R cases | pass | fail | of which R errors (Python same text) | largest gap, passing value cases | status the rule gives |
|---|---|--:|--:|--:|--:|--:|---|
| helpers_transf | the 58 `transf_*` | 849 | 849 | 0 | 135 (135) | 8.5e-13 | Measured |
| helpers_fmt | fmtp, fmtp2, fmtt, fmtx | 324 | 324 | 0 | 11 (11) | 0 (text) | Measured |
| helpers_utils | replmiss, dfround | 88 | 88 | 0 | 8 (8) | 3.5e-15 | Measured |
| reshape_long | to_long | 499 | 499 | 0 | 62 (62) | 2.1e-16 | Measured |
| reshape_table | to_table | 474 | 474 | 0 | 63 (63) | 2.1e-16 | Measured |
| reshape_wide | to_wide | 89 | 89 | 0 | 20 (20) | 0 | Measured |
| reshape_blocks | blsplit, bldiag | 107 | 107 | 0 | 8 (8) | 1.6e-15 | Measured |
| total | 11 names + the 58 transf_* | 2,430 | 2,430 | 0 | 307 (307) | 8.5e-13 | |

Part A = the old input design with R run again (803 helper + 891 reshape cases). Part B = 736 new cases with new inputs (table below). Both parts are in every row.

| group | part A | part B |
|---|--:|--:|
| helpers_transf | 559 | 290 |
| helpers_fmt | 184 | 140 |
| helpers_utils | 60 | 28 |
| reshape_long | 389 | 110 |
| reshape_table | 364 | 110 |
| reshape_wide | 59 | 30 |
| reshape_blocks | 79 | 28 |

## Tolerance (written in `TOLERANCE.md` before the first Python run, never changed)

- Numbers: |python - R| <= 1e-12 + 1e-10 * |R|. NA positions exact (NA and NaN not told apart in the comparison), Inf sign exact.
- Strings (including fmt text), row names, column names, factor levels, dim, dimnames, logicals: exact.
- R errors: Python must stop too, message equal after whitespace normalisation (307 of 307 did).
- Warnings: not counted. R warned in 737 cases (all groups), Python in 727 of those; in 10 transf cases R warned ("NaNs produced") and Python was silent; Python never warned where R did not.
- Sensitivity: part A at atol 0 instead of 1e-12 gives the same 1,694 passes. Largest relative gap among passing cases is 8.5e-13 (transf), so 1e-10 is not close to binding.
- Not vacuous: a 1e-9 relative change in 3 transf values and 1 bldiag value of the Python output was flagged in exactly those 4 of 736 cases; making `transf_ztor` 1e-9 too large failed all 3 old ztor cases.

## How it was done

- Part A. I re-ran the old `make-helpers.R` and `make-reshape.R` unchanged except for output paths (copies in `fresh/`). R reproduced the old oracles: reshape is byte-identical, helpers is identical in all 1,120 cases (only the date in the meta block differs). This also confirms the old oracle really came from metafor 5.3.4, which the old record said it could not show. The Python side reuses the port's own call evaluator and comparators from `tests/port/test_helpers.py` and `test_reshape.py` (loaded by `run_a.py`, with pytest stubbed and my tolerance substituted), and adds per-case gap accounting. That evaluator is the port's own code, so part A shares its reading of the R call text; part B is independent of it.
- Part B. `build_b.py` draws new inputs with a fixed seed and writes them to `spec-b.json` (R and Python get the same numbers). Per `transf_*`: 5 input sets (unit interval, normal, correlation range, positive, wide with NA) with the extra arguments each function takes (ni, ti, n1i/n2i, pi, pc, targs with tau2, lower, upper, sd). fmt*: 140 cases with random digits, flags, widths, separators, rounding half-way values and NA. replmiss 12, dfround 16 (random digits scalar and vector, drop0, NA). to_long and to_table: all 55 measures the functions accept, each on 2 random data sets, random `to`, `add`, `drop00`, `vlong`, one NA row, plus `var.names`, `rows`, `cols` for OR. to_wide: 30 random unbalanced long data sets with random `ref`, `grpvars`, `postfix`, `minlen`, `addid`, `addcomp`, `adddesign`. blsplit 14 (numeric or character cluster, named or unnamed, `sort`), bldiag 14 (1 to 4 blocks of random shapes).
- Re-run: `run-log.txt` has the order and the outputs.

## Discrepancies

None among the 2,430 cases. Nothing to reproduce.

The old tests' own text and the old record flag two things that I looked at and that did not turn up as failures here:
- `PROVENANCE-reshape.md` lists `to.wide-dd-all-onearm` (every study with one arm, R returns a malformed list) as an unmatched case; the current port mirrors R's malformed result (`_wide_all_onearm`) and the case passes against fresh R. The provenance text is out of date on this point.
- The old record has "1121 passes against 1120 R cases" and "979 against 978"; the extra item is `test_zz_summary`, not a case. This record counts cases only, so the counts add up.

## Harness faults met on the way (not port faults)

pytest is not installed in the miniconda Python (stubbed); `metadat` not on the R library path in the first part-B R run; about 60 of my first part-B cases were bad inputs (fmtt `val` must be scalar, fmtx `thresh` needs a scalar `x`, fmtp2 `cutoff` needs length 2, var.names/rows/cols lengths depend on the measure, transf n1i/n2i lengths, lnortord/lnortorr need `pc`), which showed up as R errors and were fixed in `build_b.py`; sending NA as a plain NaN made dfround print "NaN" in 3 cases (the port keeps R's NA apart from NaN through `R_NA`; the harness now sends R's NA).

## NOT covered

- conv_2x2, conv_delta, conv_fivenum, conv_wald and rcalc (317 + 87 old cases): not run here; the escalc-family record owns them. The old group keys `helpers` and `reshape` contain these names too, so the status of those names is the weakest of both records.
- Python-only names (RFrame, Factor, RArray, RSparse, RStrVec, RFactor, RDataFrame, NamedVector, RList): no R counterpart.
- R integer against double: the JSON inputs do not carry it. Part A compares integer-valued results by value (as the old test did); part B sends doubles only.
- Part B sends vectors only to to_long and to_table (no data frame, slab, subset, append, na.action); part A covers those. Part B has no sparse input for blsplit/bldiag, no custom `fun` for blsplit, no `order` for bldiag (part A has them). `fmtt(call = TRUE)` only in part A. NA versus NaN: not separated in outputs.
- The integral transformations (`*_int`, `*_mode`) are tested on tau2 up to 4 and a few `lower`/`upper` windows; no stress on very large tau2.
- Part A's evaluator is the port's own (see above).
- Not timed on any other platform; arm64 Mac only.

## What the integration agent needs

`record-helpers-reshape-py-fresh.json` has the layout of `py-escalc/record-escalc-py-fresh.json` and a `struct_proposal_for_gen_py` block (keys helpers_transf, helpers_fmt, helpers_utils, reshape_long, reshape_table, reshape_wide, reshape_blocks; each cases/passes with tol "1e-10", gaps False, unrec False) plus `name_to_record_proposal` (which `put()` names go with which key). gen.py would need those keys in `STRUCT`, matching `rec()` entries and `FILES` entries; I did not edit it. Because the rule takes the weakest member per name and the old `helpers` and `reshape` keys also hold conv_* and rcalc, the clean way is to split those two keys by name as proposed.

## Minutes

About 30 wall-clock minutes of agent time (clock stamps 10:04 to 10:11 cover the part that ran after reading; reading the brief, pilot report, gen.py, old oracles and tests took about 15 more). Compute is under 30 seconds in total (R 12 s, Python 10 s); no Totoro needed.
