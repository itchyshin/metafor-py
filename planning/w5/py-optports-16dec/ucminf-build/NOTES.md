# py-ucminf-16dec: ucminf build (stages A to C), 16 Dec 2026

Approved by the user after the py-optports-16dec pre-run ("Yes, build ucminf"); nlm and nloptr NO-GO; no downloads.

## Stage A: module and trace tests (commit 8beb1147, about 45 min; estimate 2 h)
- `src/metafor/_ucminf.py`: translation of ucminf 1.2.3 (UCMINF, SLINE, SPCHOL, GR, the R wrapper) from the compiled ucminf.so
  (otool disassembly; no source on the machine, nothing downloaded). BLAS through scipy.linalg.blas (Accelerate here = R's vecLib).
- `tests/test_ucminf_r.py` with new R oracles `tests/ucminf_r_oracle.json` (`ucminf_make_oracle.R`) and `tests/ucminf_r_kon.json`
  (`ucminf_make_kon.R`): 12 test-function cases (codes 1, 2, 3, 4, -4, -7; forward and central differences; given inverse Hessian;
  control args) 2061 of 2061 calls bit-equal, kon case 161 of 161; par, value, invhessian.lt and info equal. 14 passed.

## Stage B: rma_mv wiring (commit 66127ff3, about 35 min; estimate 1 to 1.5 h)
- `_mv_optim.optimise`: optimizer="ucminf" runs the translation on R's whole vector; `.chkconv` rule (1 or 2, else R's text);
  errors inside the call give R's try-error text; the scipy BFGS stand-in is removed. `rma_mv`: no "stand-in, control ignored"
  warning for ucminf (its controls are honoured).
- `tests/test_rma_mv_ucminf.py` (failing first: 4 failed before the wiring) with new live-R oracle `tests/ucminf_r_rma_mv.json`
  (`ucminf_make_rma_mv.R`): kon default raises "Optimizer (ucminf::ucminf) did not achieve convergence (convergence = 4)." with
  161/161 calls; kon ML 63/63; kon grtol=1e-4, stepmax=0.5 42/42; berkey1998 UN 147/147; bad control name gives R's try-error text.
- Record copy fits-mv-optimizers (live R, unchanged comparator and tolerance): `mv/kon/optimizer=ucminf` FAIL -> PASS; 9 of 14 pass
  (was 8); the other 5 failures unchanged (nlm, nloptr, hjk, nmk, mads). Files: fits-mv-optimizers/.

## Stage C: regression (about 25 min; estimate 1 to 1.5 h)
- bt harness (copies of docs-wire-py-14dec/bt, miniconda 3.13.2, base cb872629 vs new): 7204 cases, 0 outcome changes
  (PASS 5216, FAIL 101, SKIP 1887 both). bt-FLIPS.json.
- Unit tests touching rma_mv / _mv_optim / ucminf (12 files, venv): 133 passed, 5 skipped. Two such files
  (test_parity_gaps_phylo_mv.py, test_paper_equalto_regression.py) need matplotlib, absent in the venv; they do not use ucminf.
  No Totoro run: the change is reached only through optimizer="ucminf" in rma_mv (and its refits).
- Flips under R1 to R5 (not extended): cases fixed 1 (fits_mv 158 -> 159 of 164; R-error-text cases 159 -> 160 of 163).
  rma_mv stays Partly (5 failing: nlm, nloptr, hjk, nmk, mads). Names flipped: none. No docs overlay built.
- Not changed: rma_uni (location-scale) and rma_glmm still accept optimizer="ucminf" through their own stand-ins (no failing case).
