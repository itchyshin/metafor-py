# py-mvopt-16dec: rma_mv nlm / nloptr / ucminf stand-ins and the RmaMv `dist` harness issue (16 Dec 2026)

Read-and-measure lane. Base: combined-15dec-f (8461d4a9), scratch clone `scratchpad/py-mvopt-091551/repo`. No port source changed. The worktree metafor-py-m2 was not touched
(its `.venv` named in the brief does not exist; the Python used is `/Users/z3437171/Dropbox/Github Local/metafor-py/.venv`, 3.14.8, numpy 2.5.5, scipy 1.18.1).
Live R: 4.6.0, metafor 5.3.4 from Rlib-5.3-4 (the harness checks "5.3.4"), vecLib; rma_mv R-order path on (macOS arm64 default).

## What holds which name (from docs-wire-py-15dec-c/wiring/names-c.json, 249 of 297 Measured)
- rma_mv (Partly): the only unmatched cases are 6 of 164 in `fits_mv`, all `mv/kon/optimizer=...`: nlm, nloptr, ucminf (stand-ins) and hjk, nmk, mads (dfoptim missing in R).
  Every other rma_mv group is Measured. So rma_mv flips only if all six are closed or set aside.
- RmaMv (Partly): 2 of 383 in `rtype_rma_mv_fresh`: `a/m_nest/el/dist`, `a/m_cs/el/dist` (harness). Nothing else counts for RmaMv.
- rma, rma_uni: `ls/bcg/optimizer=nlm` is one of 22 failing `fits_ls` cases (the same nlm stand-in, rma.ls). Not a flip by itself.
No other name has a failing optimizer case; the other `/dist` ids are permutation distributions (permutest_ls, vif, addpoly), a different thing.

## Live re-measure (records/fits-mv-optimizers; R run live, port at 8461d4a9, same tolerances kind B 1e-8 + 1e-6 |R|)
14 optimizer cases: 8 pass, 6 fail, the same six as the published record.
| case | live result |
|---|---|
| nlm | pval abs 5.0e-8 (rel 1.7e-6), ci.lb 5.3e-8, sigma2[2] 5.7e-8, QMp 5.0e-8; max rel over all 44 values 6.2e-7 |
| nloptr | beta 9.3e-6 abs (5.0e-5 rel), se 4.1e-5 (4.9e-4 rel), pval 8.7e-5 (3e-3 rel), sigma2 6.6e-5; 8 quantities |
| ucminf | R: error "convergence = 4"; port returns a fit |
| hjk, nmk, mads | error text: R "Please install the 'dfoptim' package to use this optimizer." vs port "optimizer='x' is not implemented." |

## R1 check (20-seed jitter of R, random relative 1e-12 on yi and vi, seeds 1 to 20; evidence/scripts/jit.R, jit.out)
Max move of R over 20 seeds: nlm 3.4e-10 (gap 5e-8), nloptr 6.8e-11 (gap 8.7e-5), ucminf errors in 20 of 20 and at seed 0. R is stable, so R1 does not apply to any of them
(the 13 Dec lane found the same, move/gap about 1e-6). They are port deviations, not R noise. R2 to R5 do not fit nlm or nloptr: R behaves as designed (stops at its own tolerance).

## Why an exact port is the lever, and what it needs
- The port's rma_mv objective is bit-equal to R at every point of R's own optimiser traces: 53 of 53 (nloptr), 161 of 161 (ucminf), 58 of 58 (nlm), 63 of 63 (nlminb), max 0 ulps
  (evidence/scripts/obj.py, evidence/r-traces/*.tsv, recorded by tracing `.ll.rma.mv`). So a faithful port of each optimiser can be validated call by call, and would then match R's end point by construction.
- None of the three sources (R's uncmin.c, the ucminf C++ code, NLopt's bobyqa) is on this machine; only compiled libraries. The house method (nlminb, bobyqa) was translation from the algorithm with
  trace validation, with no download. Sizes below are for that method; a download of the sources (needs your yes, with file names and sizes) would cut each by about a third.
- nloptr: the port's Powell BOBYQA (`_bobyqa.py`) is not enough. R's NLopt run starts 3 duplicate evaluations, then steps +|x0| on the two non-zero coordinates, then -1 on each zero coordinate
  before +1; Powell's order is +step on all, then -step on all (evidence/scripts/b1.py). NLopt's wrapper (step scaling, bounds, ftol_rel stop at 51 iterations) must be rebuilt from the trace.
- ucminf: R reaches the optimum (value 7.958724, max gradient 1.0e-6) and stops by "zero step from line search" (code 4); metafor makes that an error (evidence/ucminf-R-output.txt).
  The ruled R2 ("R fault, not copied") is a candidate for this one case; whether it qualifies is your call. No entry was written into setaside_wire.json or any pinned file.
- hjk, nmk, mads: the 13 Dec lane marked these BLOCKED (copying R's text would tell Python users to install an R package). dfoptim is pure R code; installing it into the oracle library is a download.

## What was built (under 3 h, no ruling beyond the standing "harness-exact copies" one)
`rt-harness/run_py.dist-fix.py` (patch: patches/rt-harness-dist.patch): a copy of the 15dec-c `rt` runner in which a list of strings in an `el` case for the `dist` slot is written as a list of scalars,
like R's `list("euclidean", "euclidean")`. The comparator is the unchanged `compare.py`, tolerance unchanged, strings compared exactly. Original harness and records untouched.
Result on the whole result-types record (3349 cases, port at 8461d4a9): baseline copy reproduces the published 3329 pass; fixed copy 3331 pass; flips: the two `dist` cases FAIL to PASS; pass to fail: none
(rt-harness/FLIPS.json, compare-details.*.json). RmaMv would read 383 of 383. No source file changed, so the unit tests are unaffected; a full Totoro suite was not needed.
Wiring still to do (not done, docs not published): regenerate record-w2-result-types-py-fresh-r5.json from compare-details.dist-fix.json (make_record.py), rebuild, check.

## Flips and the expected count
- Under existing rules: RmaMv flips (249 to 250). rma_mv stays Partly (nlm, nloptr, hjk, nmk, mads fit no rule; ucminf only with an R2 acceptance).
- If you also accept R2 for ucminf and set aside or port the others: rma_mv is 251 only when all six are closed. Not reachable without a ruling or 24 to 50 h of ports plus a dfoptim install.
- Hours to close rma_mv by ports: nlm 12 to 20, nloptr 8 to 14, ucminf 8 to 14, dfoptim trio 4 to 8 = 32 to 56 h. Over the 3 h line, so this is a plan and a pre-run result only, not run.

## Rulings left to you (not decided here)
1. Accept the `dist` serializer copy for RmaMv (the 13 Dec lane filed it as "representation, not changed").
2. ucminf: R2 for the one case, or a port.
3. hjk, nmk, mads: install dfoptim into the oracle library (download), or a set-aside class for "R package absent in the oracle library".
4. Whether to go ahead with the nlm / nloptr / ucminf ports (32 to 56 h in total; the pre-run evidence above, bit-equal objective at all 335 trace points, is the go/no-go input).

## Wiring (16 Dec, after the ruling accepting the dist serializer copy)
Base 8461d4a9. New record docs-port/records/fresh/record-r7b-rt.json (the r7 rt record with the 19 field changes the lane's own make_record.py gives, plus rerun_16dec; record-r7-rt.json untouched); fresh_records.py points rt at it and adds a 16 December repair sentence (_R7_REPAIR); gen.py adds RmaMv to MAC_ONLY_NAMES (on the earlier rma_mv path 1 RmaMv case plus 5 others differ: wiring/legacy-path-compare-details.json) and says "15 and 16 December"; check.py record-count pins 155/8 to 156/9.
Negative control: a wrong dist value, and the old character-vector form, both still FAIL (wiring/negative-control-compare-details.json). fresh_records --write, gen, sphinx -E -a -W --keep-going, check: all exit 0, claim problems 0, leak grep 0. Built site: scratchpad/py-mvopt-091551/repo/docs-port/_build/html (not published).
Result: Measured 219 + 31 set aside = 250 of 297 (was 249); Partly 46 (was 47). Only RmaMv changes label; no name moves down. Generated docs-port/source files are not committed (a base build also rewrites 348 of them).
