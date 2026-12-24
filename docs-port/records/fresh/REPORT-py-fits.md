# Report: Python port, FITS lane, clean rerun (4 December 2026)

Replaces the 3 December report (kept as `py-fits/REPORT-py-fits.3dec.md`; its numbered discrepancy list is still the reference for items not repeated here). R metafor 5.3.4 from `/Users/z3437171/metafor-work/Rlib-5.3-4` is ground truth: main run R 4.6.0 (1,203 cases), clubSandwich group R 4.5.2 + clubSandwich 0.6.1 (115 cases). Python: `/Users/z3437171/metafor-work/metafor-py-m2`, `PYTHONPATH=src`. Nothing committed or published; no tolerance changed.

## What changed against the 3 December record

1. **R oracle regenerated with `options(na.action = "na.omit")` reset before every case** (`run_r.R`). The 3 December oracle was contaminated: a failed model-matrix build in `rma.uni` leaves `na.pass` set for the rest of the R session. The regenerated `out-r.json` (R 833.9 s, 4 Dec 05:47 to 06:01) is identical to the first clean run of 3 Dec 16:50 except for the one case in point 2.
2. One harness setting: `mvprint/slope-UN` is now printed at width 80 in R (the port wraps at R's default 80; the harness printed at 200). This is the only case wider than 80 columns. Not a tolerance.
3. Python rerun on the current src (877.9 s, 05:47 to 06:01; src state in `py-fits/src-state-final.txt`).
4. New evidence file: every failing case was rerun in R with each non-integer data value moved by one unit in the last place (`run_r_jitter.R`, 189 s) and R was compared with R under the same tolerances (`compare-r-vs-rjitter.json`). A case where R does not reproduce itself cannot be matched by any port.

## Result

1,318 R cases, **1,225 pass, 93 fail**, 0 skipped (1,225 + 93 = 1,318). 163 R-error cases, same text in the port in 159. Of the 93 failures, **57 are cases where R itself does not reproduce to the tolerance after a one-ulp change of the inputs**; 36 are not explained that way (listed below).

| group (STRUCT key) | R cases | pass | fail | of which R not reproducible under 1-ulp jitter | other | R errors (same text) | largest relative gap in passing cases, kind A / B |
|---|--:|--:|--:|--:|--:|--:|---|
| uni | 359 | 355 | 4 | 4 | 0 | 45 (45) | 1.1e-10 / 0 |
| uni_print | 132 | 132 | 0 | 0 | 0 | 0 (0) | 0 / 0 |
| uni_methods | 175 | 169 | 6 | 1 | 5 | 17 (17) | 6.1e-11 / 0 |
| permutest | 37 | 32 | 5 | 5 | 0 | 5 (5) | 0 / 2.3e-07 |
| mv | 164 | 150 | 14 | 8 | 6 | 30 (26) | 0 / 3.9e-07 |
| mv_print | 13 | 13 | 0 | 0 | 0 | 0 (0) | 0 / 0 |
| mv_methods | 44 | 42 | 2 | 0 | 2 | 3 (3) | 0 / 0 |
| glmm | 57 | 38 | 19 | 0 | 19 | 13 (13) | 0 / 6.2e-07 |
| glmm_print | 8 | 5 | 3 | 0 | 3 | 1 (1) | 0 / 0 |
| glmm_methods | 16 | 16 | 0 | 0 | 0 | 13 (13) | 0 / 0 |
| ls | 50 | 31 | 19 | 19 | 0 | 8 (8) | 0 / 3.4e-07 |
| ls_print | 5 | 2 | 3 | 2 | 1 | 0 (0) | 0 / 0 |
| ls_methods | 15 | 10 | 5 | 5 | 0 | 0 (0) | 0 / 0 |
| selmodel | 106 | 97 | 9 | 9 | 0 | 17 (17) | 0 / 3.8e-07 |
| sel_print | 11 | 10 | 1 | 1 | 0 | 0 (0) | 0 / 0 |
| sel_methods | 11 | 10 | 1 | 1 | 0 | 0 (0) | 0 / 4.7e-09 |
| club | 115 | 113 | 2 | 2 | 0 | 11 (11) | 2.1e-12 / 0 |
| total | 1318 | 1225 | 93 | 57 | 36 | 163 (159) | |

Tolerances (unchanged, fixed in `build_spec.py` before the first run): kind A |py - R| <= 1e-12 + 1e-10 |R|; kind B <= 1e-8 + 1e-6 |R|; kind S every printed line equal after stripping trailing blanks; NA positions, strings, counts, names, dimensions exact; error texts equal after whitespace normalisation.

Status reading (I do not set labels): by the weakest-member rule no group with a failure is fully matched. Groups with 0 failures: uni_print 132 of 132, mv_print 13 of 13, glmm_methods 16 of 16 (13 of those 16 are R-error cases, so only 3 computed cases).

## The 57 failures inside R's own noise (not attainable)

Evidence per case in `compare-r-vs-rjitter.json` (R against jittered R, same tolerance, FAIL). A second check, `r-noise-rowreversal.out`: reversing the row order of the data changes R's own rma.ls `se.alpha` from 0.0701795 to 0.0701668 (1.8e-4 relative; the port's gap to R is 1.8e-5) and R's selmodel se on dat.hackshaw1998 `alternative="less"` from 0.1018 to 0.1051 (3 percent; port gap 2.6 percent).

- rma.ls, 19 fits + 2 prints + 5 methods + 5 permutest (31): `numDeriv::hessian` with r = 8 takes steps down to about 1e-10 around alpha, so the last bits of the log-likelihood decide `se.alpha` at 1e-5 to 1e-4. alpha itself agrees to 3e-10. The permutation cases inherit this (a refit that converges in R and not in the port, or the reverse, shifts the random stream).
- selmodel, 9 fits + 1 print + 1 confint (11): same Hessian mechanism; `sel/kon/truncest/alternative=less` is notable: jittered R gives beta 0.323905269926582, the port 0.32390526992667, unjittered R 0.3259981.
- rma.mv, 8: `mods = ~ outcome + year` on dat.berkey1998 (7 cases, year about 1983 next to an intercept: ill-conditioned; R moves by up to 3.5e-5 under jitter) and `mv/edge/zerovar`.
- rma.uni, 4 (`mods = ~ year + ablat`, QEp 1e-9; the port is the closer one to exact arithmetic, see FIXES-python-3) and `anova/att-ls` (1).
- clubSandwich, 2 (`hack-design` se: R moves 4.2e-10 under jitter, port gap 2.2e-10, bound 1e-10).

## The 36 other failures

- rma.glmm, 19 fits + 3 prints (22). Not this lane's function to edit (another agent owns `rma_glmm`). The inputs are counts, so the jitter check does not apply to them. Unchanged from FIXES-python-3: glmer simplex stopping point (1e-6 to 7e-5), CM.EL Wald QE and se, and `measure="RR"` not implemented (`glmm/RR-error`).
- rma.mv optimisers that the port does not translate (6): `nlm` (pval 1.7e-6), `nloptr` (beta 5.0e-5), `ucminf` (R stops "did not achieve convergence (convergence = 4)", the port's stand-in converges), and `hjk`/`nmk`/`mads` (R: "Please install the 'dfoptim' package to use this optimizer." because dfoptim is not installed in this R; port: "optimizer='hjk' is not implemented."). The R text describes this R installation, so it was not copied.
- Shape of the returned object, values equal (7): `predict(vcov=TRUE)` column names `ci_lb` against `ci.lb`; `anova(X=)` `hyp`; `fitstats()` (3); `ranef()` of rma.mv (2). Changing these changes the port's public interface; left for the owner.
- `lsprint/scale-only` (1): fourth printed decimal of a confidence limit (0.1373 against 0.1372); it follows the `se.alpha` noise above, although the printed R line itself did not move under this particular jitter.

## R faults seen (not copied)

- `rma.uni`/`rma.mv` leave `options(na.action = "na.pass")` set after a failed model-matrix build.
- `rma.glmm` CM.EL on dat.bcg: "Cannot fit ML model. Optimizer (nlminb) did not achieve convergence" in this install (12 cases; the port gives the same text).

## Not covered

As in the 3 December report: plots, gosh, emmprep, reporter, rma.mh/rma.peto, exact permutation above k = 8, sparse and spatial rma.mv, dfoptim optimisers, `club/err/glmm`. The jitter check was run on the failing cases only, with one fixed jitter pattern.

## Files (`planning/w5/py-fits/`)

`run_r.R`, `out-r.json`, `out-r-club.json`, `run_py.py`, `out-py.json` (final), `out-py.run-0522.json` and `compare-details.run-0522.json` (pass before this lane's fixes: 96 fail), `compare.py`, `compare-details.json`, `compare-final.out`, `make_record.py`, `record-fits-py-fresh.json` (with `struct_proposal_for_gen_py` and `r_noise_check`), `run_r_jitter.R`, `out-rjit*.json`, `compare-r-vs-rjitter.json`, `jitter-ids.json`, `r-noise-rowreversal.R/.out`, `report-table.md`, `spec.json` (`spec.prev.json` = before the width setting), `rerun.sh`, `r45-launcher.sh`. Rerun: `./rerun.sh` (about 30 minutes).

Minutes: about 45 wall clock (05:33 to 06:15), of which two R runs and two Python runs of 14 minutes each ran in the background.
