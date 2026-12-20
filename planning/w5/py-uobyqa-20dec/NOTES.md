# py-uobyqa: why `ls/bcg/optimizer=uobyqa` differs (20 December 2026)

Source read: `py-p100-a-20dec` (a4b51286), scratch clone `~/local-scratch/lanes/py-uobyqa`. **No source change, no commit, no ref** (no small faithful fix exists). R 4.6.0, metafor 5.3-4, minqa 1.2.8, numDeriv; Mac only, each run under 15 s.

## What fails

Only the scale standard errors and what follows from them (`se.alpha`, `zval.alpha`, `pval.alpha`, `ci.lb.alpha`; 8 elements, 4.7e-5 and 1.67e-4 relative). `alpha` itself agrees with R to 3e-9, the likelihood to 1e-15.

## Cause (two parts, both shown)

1. **R's standard error is not a smooth function of the end point.** R takes `numDeriv::hessian(.ll.rma.ls, x = alpha, r = 8)`. In the optimiser's rescaled coordinates the second coefficient is about -0.0105, so the smallest step is 0.1 x 0.0105 / 128 = 8e-6, and a second difference of a value near 8 at that step carries rounding error of about 1e-4 of the Hessian. Measured in R (`r4.R`, `r2.R`):
   - moving R's own end point by one unit in the last place changes `se.alpha` by up to 1.9e-5 and 7.1e-5 (relative);
   - over 2000 end points within 3e-8 of R's: sd 1.5e-5 and 5.5e-5, range -4.0e-5 to +6.4e-5 and -1.4e-4 to +2.3e-4;
   - a stable Hessian (`r = 4` or `6`) gives 1.204848 and 0.0795759; R's default value scatters around that.
   The same R fit on the data passed with 17 digits instead of the harness's inputs ends 2e-8 away and gives `se.alpha` 7e-6 different from the stored R value.
2. **The port does not run UOBYQA.** For `uobyqa` in `rma.ls` it warns and uses its BFGS + Newton stand-in (`rma_uni.py`, `_fit_ls`, last `elif free.any():` branch), which stops 3e-8 from R's end point, and it does so outside the R-arithmetic scope (`rma_uni()` wrapper: only `nlminb` and `nlm` enter `_ls_r_scope`).

Proof (`p1.py`, `p2.py`): with R's exact end point put in place of the stand-in's result, the port gives R's `alpha` to the bit but `se.alpha` 5.8e-7 and 2.1e-6 off; with R's end point **and** `_ls_r_scope`, all four numbers equal R's to 17 digits. `nlminb` and `nlm` on the same data equal R to 17 digits. So the Hessian code is right; the only missing piece is R's end point, bit for bit.

Consequence: no stand-in can match. The gap in the record (4.7e-5, 1.67e-4) is about 2 sd of the difference of two draws from the scatter in part 1; on the 17-digit data the same port against the same R is 1.5e-5 and 5.3e-5 apart. The seed test (R moves 0.46 of the gap) measures a smaller thing than this scatter.

## Options for the owner

A. **Translate UOBYQA** (needs approval: a new third-party optimiser). What I would do: Powell's UOBYQA, UOBYQB, TRSTEP, LAGMAX as called by `minqa::uobyqa` (defaults from `commonArgs`, already in `_bobyqa.py`), new file `_uobyqa.py` in the manner of `_bobyqa.py`, fused multiply-add sites read from the installed `minqa.so`; one new branch in `_fit_ls` next to the `nlm` one; add `"uobyqa"` to the tuple in the `rma_uni()` wrapper. Oracle already here: `r-uobyqa-trace.tsv` (all 77 points and values of the R fit in hex; start `-0x1.7dd5a4a372c17p-1 -0x1.263e5bbd17479p+0`, end `-0x1.489141aa3694bp+1 -0x1.598e47ad2ec07p-7`). Licence: minqa is GPL-2, Powell's Fortran is distributed in it; the port's translated files carry GPL-2.0-or-later headers, so the header would have to say GPL-2 for this file or follow whatever was ruled for `_bobyqa.py`. Limits: bit-equal on macOS arm64 only (as `nlminb`, `nlm`, `bobyqa`); elsewhere rounding moves the end point and `se.alpha` moves by the scatter above. The minqa source is not on this machine and no download is allowed, so the Fortran text would come from memory checked against the disassembly, as for BOBYQA. Size: roughly a day's lane.
B. **Call the compiled `minqa.so`**: not workable without R at run time. `_uobyqa_` is exported, but its objective is hard-wired (`bl _calfun_`, 5 direct calls) to minqa's own `calfun_`, which calls an R closure through Rcpp inside a running R session; the library links `libR.dylib` and R's `libgfortran`. The port has no path that calls R's compiled code for an optimiser: `_nlm.py`, `_bobyqa.py`, `_nlopt.py` are pure-Python translations (ctypes is used only for `hypot` and vecLib BLAS). So the "nlm precedent" is a translation, not a call.
C. **Leave it and rule on the label**: retire the old R1 entry (rma, rma_uni read Partly), or rule that this scatter of R's own Hessian is a set-aside class. Evidence above; not decided here.

## Seen nearby, not touched

- `ls/bcg/optimizer=optim`, `=BFGS`, `=Nelder-Mead`: port `alpha` equals R to 1e-12 or better, `se.alpha` differs by 0.7e-5 to 5e-5. Same mechanism (these optimisers are outside `_ls_r_scope`); adding them to the scope may close them without any new optimiser. Not tried.
- The stand-in's start value differs from R's by a few units in the last place (`alpha_init[free]` is used, not the R-order `x_init`).

## Not checked

Harness rerun, full tests, other data sets, other platforms, `newuoa`/`bobyqa` in `rma.ls` (same stand-in, no harness case).

---

# Part 2: option A done (owner: "Yes, translate it"), 20 December 2026

Ref `py-p100-uobyqa-20dec`, one commit on `py-p100-a-20dec` (a4b51286). No push.

## Download

`https://cran.r-project.org/src/contrib/minqa_1.2.8.tar.gz`, 54644 bytes, sha256 `5941e4b9b01978fc6d9fe24e6ca60cca66883fe9fa6ff3cbfa32aa1ac9db5467`, into `~/local-scratch/lanes/minqa-src/dl-20dec/` (unpacked in `x/`; read only, not installed, not run).

Licence found: `DESCRIPTION` says `License: GPL-2`. The tarball has no LICENSE or COPYING file and the Fortran files have no licence header (only Powell's name in the comments). The port is `GPL-2.0-only` (`pyproject.toml`), so the translation fits; the new file is labelled `GPL-2.0-only`. `NOTICE` and `src/metafor/PROVENANCE.md` each got an entry.

## What was added

- `src/metafor/_uobyqa.py`: UOBYQA, UOBYQB, TRSTEP, LAGMAX and the R interface (`minqa_uobyqa`), in the manner of `_bobyqa.py`. Fused multiply-add sites read from the disassembly of the installed `minqa.so` with its line table (scripts `dis/map.py`, `dis/map2.py` in the scratchpad were throwaway; the rule is in the module docstring).
- `rma_uni.py`: `optimizer="uobyqa"` in a location-scale fit with log link, no `optbeta`, no `randhet`, two or more scale coefficients now runs the translation inside `_ls_r_scope` (macOS arm64 default; `METAFOR_MV_RLINALG=0` opts out as before). `rhobeg`, `rhoend`, `maxfun` are passed on. No stand-in warning in that case.
- Tests: `tests/test_uobyqa_minqa.py` (10 R traces, 2 to 6 parameters, 20 to 307 evaluations, every point equal to R's to the bit; oracle `tests/uobyqa_oracle.json` from `tests/uobyqa_make_oracle.R`), `tests/test_rma_ls_uobyqa.py` (BCG fit equal to R to the bit: alpha, se.alpha, beta, se; all 27 evaluations of the fit; a second fit with `rhobeg`, `rhoend`; nlminb unchanged; one scale coefficient keeps the stand-in).

## Checks run

- New tests: 17 pass; with `METAFOR_MV_RLINALG=0`: 16 pass, 1 skipped.
- The harness case on the harness inputs (`inputs.json`, stored `out-r.json`): largest relative difference 3.8e-15 over alpha, se.alpha, zval, pval, CI, beta, se, tau2, QS; no warning (the record had 8 failing elements and a Python-only warning).
- 24 existing test files that touch location-scale fits or optimisers: 360 pass, 1 fails (`test_rma_ls_r_order.py::test_opt_out_is_the_earlier_path`), and that one fails the same way without this change. Two more files could not be collected (no matplotlib in the venv).

## Limits and things not covered

- Bit-equal on macOS arm64 only. Elsewhere, or with the opt-out, the end point differs in the last places and `se.alpha` moves by the numDeriv scatter of part 1 (about 1e-5 to 1e-4).
- 52 of 749 lines of the translation are not reached by any trace: the degenerate exits of TRSTEP (zero Hessian or gradient, zero pivots, the early multiple-of-D exit), the short exit of LAGMAX, the `ierr = 2101` return.
- A non-finite objective value: R's own routine never returned on one test function (replaced by the largest double, it loops); no oracle case, and the port may loop there too.
- Still stand-ins: `uobyqa` with `optbeta`, with `randhet`, with one scale coefficient (R's Fortran reads past its arrays there), and in `rma.mv`; `newuoa` and `bobyqa` in `rma.ls`.
- Not run: the full test suite, the fits harness (`run_py.py`, about 19 min), `gen.py`. The record `docs-port/records/p100/rerun/fits` still shows the old failure until the integrator reruns it; `setaside_supersede_p100.json` then needs its uobyqa entry dropped (not edited here).
- Commit trailer: the lane rules ask for "Claude Sonnet 5.5"; this session runs as Claude Fable 5.2, so the trailer says that.
