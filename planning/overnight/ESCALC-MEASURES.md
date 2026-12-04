# escalc measure coverage: R metafor 5.3-4 vs Python vs Julia

Measured 2026-11-28 from the code, not from earlier notes.

## How it was measured

- **R list**: the `is.element(measure, c(...))` check at the top of `R/escalc.r` in the pinned source (commit 0031b3ea). 90 codes, commented-out ones (ICC, ZICC) excluded.
- **Python / Julia**: each code is searched as a quoted string in `src/metafor/escalc.py` and `src/port/escalc.jl`, then confirmed by running it against R (the two oracles below). Both ports dispatch all 90 codes.
- **HR, HD**: R accepts these codes but has no compute path for them (only labels in `.setlab()`); without `yi` R stops. Both ports do the same, and the W1 oracle checks the error.

## Result

The task note said about 40 of 90 measures were covered. That note was out of date: **all 90 measures were already in both ports and already checked against R** (W1 oracle, `planning/w1/oracle-escalc.json`, 2253 escalc calls). No measure was missing, so no translation was needed and no source file was edited.

What was added instead is a systematic option sweep, so each measure x option cell is checked, not only the cells W1 happened to pick:

- `tests/port/oracle_escalc_more/gen_oracle.R`: R 5.3-4 oracle on simulated inputs (seed 20261128, k = 8, with zero cells, a double-zero table, boundary proportions and one NA per family). It covers (a) every measure x all 14 vtype codes x correct TRUE/FALSE, (b) a per-study vtype vector made from the vtypes R accepted, (c) every count measure (34) x add {0, 0.5, 1} x to {only0, all, if0all, none} x drop00 {FALSE, TRUE}, (d) MPORM with `pi` instead of `ri`. 3346 cases, 996 of them recorded R errors.
- Python: `tests/port/test_escalc_more.py`. Julia: `test/port/runtests_escalc_more.jl` (oracle copied to `test/port/oracle_escalc_more/` so the Julia repo stands alone, for example on Totoro). Both compare yi and vi at rtol 1e-10 with exact NA positions, and the exact R error message.

## Test results (Mac, one process at a time)

| Suite | Before | After |
|---|---|---|
| Python `tests/port/test_w1_escalc.py` | 2254 passed | 2254 passed (no source change) |
| Julia `test/port/runtests_w1_escalc.jl` | 2253 / 2253, 0 message mismatches | same (no source change) |
| Python `tests/port/test_escalc_more.py` (new) | n/a | 3346 passed |
| Julia `test/port/runtests_escalc_more.jl` (new) | n/a | 3346 / 3346 |

## One documented exception: R's gsl is wrong for UCOR here

UCOR study 7 (ri = -0.053, ni = 18) needs 2F1(1/2, 1/2; 8; x) with x = 1 - ri^2 = 0.997191. R calls `gsl::hyperg_2F1` (gsl 2.1-9), which returns 1.0370573. That is larger than the value at x = 1, Gamma(8) Gamma(7) / Gamma(7.5)^2 = 1.0363284. A series with positive terms cannot exceed its value at x = 1, so gsl is wrong at this point (c - a - b = 7 is an integer and x is near 1). A 50-digit series gives 1.03620720111444284862. scipy, the Python port and the Julia port all agree with it to 1e-16.

The same gsl error affects vtype "UB" (2F1(1, 1; 9; x): gsl 1.1460765, exact 1.1423227, so vi is 0.07445 in R vs 0.0709354 exact), and vtype "AV" carries it into every row through the weighted mean of yi (about 1e-6 relative). In those 7 cases the tests check the port against the 50-digit values at rtol 1e-13, and R's numbers only within the size of the gsl error. Every other cell is at 1e-10.

Decision needed (not made here): stay with the correct value (current behaviour), or copy gsl's error to match R exactly. Copying it would mean porting GSL's `hyperg_2F1` (GPL-3) into both ports. Recommendation: keep the correct value and list it as a known R-side difference. In practice it only matters for UCOR with even ni and |ri| close to 0.

## Coverage table

"W1" is the existing oracle; "Sweep" is the new one. "vtypes R accepts" is measured from the sweep (single vtype, correct = TRUE, no R error).

| Measure | In R | Python | Julia | W1 oracle (ok / R error) | Sweep (ok / R error) | vtypes R accepts |
|---|---|---|---|---|---|---|
| ABT | yes | yes | yes | 17 / 0 | 29 / 0 | all (vtype ignored) |
| AHW | yes | yes | yes | 17 / 0 | 29 / 0 | all (vtype ignored) |
| ARAW | yes | yes | yes | 17 / 2 | 29 / 0 | all (vtype ignored) |
| AS | yes | yes | yes | 28 / 0 | 53 / 0 | all (vtype ignored) |
| AUC | yes | yes | yes | 7 / 10 | 9 / 20 | LS, LS2, H0, MAX |
| AUCCN | yes | yes | yes | 16 / 3 | 29 / 0 | all (vtype ignored) |
| AUCN | yes | yes | yes | 11 / 10 | 11 / 18 | LS, LS2, LS3, HO, H0 |
| CLES | yes | yes | yes | 7 / 12 | 9 / 20 | LS, LS2, H0, MAX |
| CLESCN | yes | yes | yes | 16 / 3 | 29 / 0 | all (vtype ignored) |
| CLESN | yes | yes | yes | 11 / 10 | 11 / 18 | LS, LS2, LS3, HO, H0 |
| COR | yes | yes | yes | 10 / 13 | 11 / 18 | LS, AV, H0, H0a, H0b |
| CVLN | yes | yes | yes | 28 / 1 | 29 / 0 | all (vtype ignored) |
| CVR | yes | yes | yes | 10 / 19 | 5 / 24 | LS, LS2 |
| CVRC | yes | yes | yes | 10 / 20 | 5 / 24 | LS, LS2 |
| D2OR | yes | yes | yes | 21 / 0 | 29 / 0 | all (vtype ignored) |
| D2ORL | yes | yes | yes | 21 / 0 | 29 / 0 | all (vtype ignored) |
| D2ORN | yes | yes | yes | 21 / 0 | 29 / 0 | all (vtype ignored) |
| GEN | yes | yes | yes | 28 / 7 (incl. calls with yi and no measure; plus 2 calls with neither, R error) | not swept (yi/vi pass-through) |  |
| HD | yes | no (no compute path, as R) | yes (no compute path, as R) | 0 / 1 | 0 / 0 |  |
| HR | yes | no (no compute path, as R) | yes (no compute path, as R) | 0 / 1 | 0 / 0 |  |
| IR | yes | yes | yes | 29 / 2 | 53 / 0 | all (vtype ignored) |
| IRD | yes | yes | yes | 29 / 0 | 53 / 0 | all (vtype ignored) |
| IRFT | yes | yes | yes | 30 / 0 | 53 / 0 | all (vtype ignored) |
| IRLN | yes | yes | yes | 29 / 0 | 53 / 0 | all (vtype ignored) |
| IRR | yes | yes | yes | 30 / 1 | 53 / 0 | all (vtype ignored) |
| IRS | yes | yes | yes | 30 / 0 | 53 / 0 | all (vtype ignored) |
| IRSD | yes | yes | yes | 30 / 0 | 53 / 0 | all (vtype ignored) |
| MC | yes | yes | yes | 16 / 1 | 29 / 0 | all (vtype ignored) |
| MD | yes | yes | yes | 5 / 11 | 7 / 22 | UB, LS, HO |
| MN | yes | yes | yes | 4 / 13 | 5 / 24 | LS, HO |
| MNLN | yes | yes | yes | 16 / 1 | 29 / 0 | all (vtype ignored) |
| MPOR | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| MPORC | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| MPORM | yes | yes | yes | 26 / 14 | 42 / 22 | LS, AV, H0 |
| MPPETO | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| MPRD | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| MPRR | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| OR | yes | yes | yes | 43 / 11 | 31 / 22 | LS, AV, H0 |
| OR2D | yes | yes | yes | 16 / 11 | 31 / 22 | LS, AV, H0 |
| OR2DL | yes | yes | yes | 16 / 11 | 31 / 22 | LS, AV, H0 |
| OR2DN | yes | yes | yes | 16 / 11 | 31 / 22 | LS, AV, H0 |
| PAS | yes | yes | yes | 32 / 0 | 53 / 0 | all (vtype ignored) |
| PBIT | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| PCOR | yes | yes | yes | 6 / 13 | 5 / 24 | LS, AV |
| PETO | yes | yes | yes | 29 / 0 | 53 / 0 | all (vtype ignored) |
| PFT | yes | yes | yes | 33 / 0 | 53 / 0 | all (vtype ignored) |
| PHI | yes | yes | yes | 22 / 11 | 31 / 22 | LS, ST, CS |
| PLN | yes | yes | yes | 19 / 12 | 29 / 24 | LS, AV |
| PLO | yes | yes | yes | 20 / 12 | 29 / 24 | LS, AV |
| POMPMC | yes | yes | yes | 16 / 0 | 29 / 0 | all (vtype ignored) |
| POMPMD | yes | yes | yes | 5 / 11 | 7 / 22 | UB, LS, HO |
| POMPMN | yes | yes | yes | 4 / 12 | 5 / 24 | LS, HO |
| PR | yes | yes | yes | 23 / 14 | 31 / 22 | UB, LS, AV |
| PRZ | yes | yes | yes | 31 / 0 | 53 / 0 | all (vtype ignored) |
| R2 | yes | yes | yes | 8 / 11 | 9 / 20 | LS, LS2, AV, AV2 |
| R2F | yes | yes | yes | 5 / 13 | 2 / 26 | LS |
| RBIS | yes | yes | yes | 21 / 0 | 29 / 0 | all (vtype ignored) |
| RD | yes | yes | yes | 32 / 10 | 33 / 20 | UB, LS, AV, H0 |
| REH | yes | yes | yes | 16 / 2 | 29 / 0 | all (vtype ignored) |
| ROM | yes | yes | yes | 20 / 10 | 11 / 18 | LS, LS2, HO, AV, AVHO |
| ROMC | yes | yes | yes | 10 / 20 | 5 / 24 | LS, LS2 |
| RPB | yes | yes | yes | 10 / 11 | 7 / 22 | LS, ST, CS |
| RR | yes | yes | yes | 98 / 37 | 31 / 22 | LS, AV, H0 |
| RTET | yes | yes | yes | 28 / 0 | 53 / 0 | all (vtype ignored) |
| SDLN | yes | yes | yes | 28 / 1 | 29 / 0 | all (vtype ignored) |
| SMCC | yes | yes | yes | 10 / 10 | 9 / 20 | UB, LS, LS2, H0 |
| SMCR | yes | yes | yes | 6 / 11 | 9 / 20 | UB, LS, LS2, H0 |
| SMCRH | yes | yes | yes | 4 / 13 | 5 / 24 | LS, LS2 |
| SMCRP | yes | yes | yes | 3 / 14 | 2 / 26 | LS |
| SMCRPH | yes | yes | yes | 4 / 13 | 5 / 24 | LS, LS2 |
| SMD | yes | yes | yes | 19 / 11 | 13 / 16 | UB, LS, LS2, LS3, AV, H0 |
| SMD1 | yes | yes | yes | 8 / 8 | 13 / 16 | UB, LS, LS2, LS3, AV, H0 |
| SMD1H | yes | yes | yes | 16 / 0 | 29 / 0 | all (vtype ignored) |
| SMDH | yes | yes | yes | 5 / 11 | 7 / 22 | LS, LS2, LS3 |
| SMN | yes | yes | yes | 16 / 0 | 29 / 0 | all (vtype ignored) |
| SPCOR | yes | yes | yes | 6 / 13 | 5 / 24 | LS, AV |
| UCOR | yes | yes | yes | 8 / 11 | 7 / 22 | UB, LS, AV |
| VR | yes | yes | yes | 10 / 19 | 5 / 24 | LS, LS2 |
| VRC | yes | yes | yes | 4 / 13 | 5 / 24 | LS, LS2 |
| YUQ | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| YUY | yes | yes | yes | 27 / 0 | 53 / 0 | all (vtype ignored) |
| ZBIS | yes | yes | yes | 21 / 0 | 29 / 0 | all (vtype ignored) |
| ZCOR | yes | yes | yes | 19 / 2 | 27 / 2 | LS, LS2, LS3, HO, ST, CS, AV, AV2, AVHO, H0, H0a, H0b, MAX |
| ZPB | yes | yes | yes | 10 / 11 | 7 / 22 | LS, ST, CS |
| ZPCOR | yes | yes | yes | 18 / 0 | 29 / 0 | all (vtype ignored) |
| ZPHI | yes | yes | yes | 17 / 11 | 31 / 22 | LS, ST, CS |
| ZR2 | yes | yes | yes | 5 / 13 | 2 / 26 | LS |
| ZR2F | yes | yes | yes | 5 / 13 | 2 / 26 | LS |
| ZSPCOR | yes | yes | yes | 6 / 13 | 5 / 24 | LS, AV |
| ZTET | yes | yes | yes | 28 / 0 | 53 / 0 | all (vtype ignored) |

Totals: W1 1641 / 612 ; sweep 2350 / 996
