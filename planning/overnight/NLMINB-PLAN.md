# Porting R's `nlminb` (PORT library) to Python and Julia: feasibility and plan

Status: PLAN ONLY. Nothing in `src/`, `tests/` or `docs-port/` was changed. No commit.
Date: 2026-11-28. Estimated full effort exceeds 3 hours, so the user rule applies:
the full port needs an approved plan and a pre-run test first. This document is that plan.

## 1. Summary

- metafor calls `nlminb()` **without a gradient, Hessian or bounds** in its two default paths
  (`rma.uni` location-scale and `rma.mv`). So the only driver needed for metafor's defaults is
  **`drmnf`** (unbounded, finite-difference gradient). This is the smallest of the six drivers.
- A measurement made tonight (Section 5) drove R's own compiled `drmnf` from Python through `ctypes`,
  using the **existing Python likelihoods unchanged**. It reproduced R's `nlminb` on Rosenbrock
  bit for bit, and closed most location-scale and `rma.mv` optimiser gaps. This is strong evidence that a
  faithful port of `drmnf` would fix those cases.
- Effort (translation, line-faithful, with golden tests):
  - `drmnf` only: Python 13-18 h, Julia 9-13 h.
  - All six drivers: Python 32-42 h, Julia 22-30 h.
- Recommended order: Stage A (`drmnf`) in Python, then in Julia. Stop and re-measure before Stages B and C,
  which no current failing case needs.

## 2. Source size (measured, not estimated)

R source for R 4.6.0 is not on disk (the R framework ships only the compiled `stats.so`). I downloaded
the three files from the public read-only R source mirror (`github.com/wch/r-source`, trunk) into the
session scratchpad, for counting only. The trunk files may differ slightly from the R 4.6.0 sources.
The bit-identical result in Section 5 suggests the algorithm has not changed.

| File | Lines | Role |
|---|---:|---|
| `src/library/stats/src/portsrc.f` | 12,731 (6,754 non-comment) | 69 Fortran units: nlminb drivers plus the nls (`drn2g*`) and partially linear (`drnsg*`) drivers |
| `src/library/stats/src/port.c` | 613 | C glue: `Rf_divset` (defaults), BLAS-like helpers (`dd7tpr`, `dv2nrm`, `dv7scp`, ...), the reverse-communication loop `port_nlminb` |
| `src/library/stats/src/port.h` | 100 | prototypes |
| `src/library/stats/R/nlminb.R` | 138 | R wrapper: `iv`/`v` sizes (`78+3n`, `130+n(n+27)/2`), control-name mapping, messages |

Call-graph closure per driver (script `nlminb-probe/reach.py`, output `nlminb-probe/reach_out.txt`):

| Driver | Use in `nlminb` | Fortran units | Non-comment lines | Extra over `drmng` |
|---|---|---:|---:|---|
| `drmnf` | no gradient, no bounds (**metafor default**) | 17 | 1,160 | `DS7GRD` (Stewart finite-difference gradient), `DRMNF` |
| `drmng` | gradient given | 15 | 1,029 | core: `DRMNG`, `DA7SST` (convergence and trust region), `DD7DOG` (double dogleg), `DL7UPD`/`DW7ZBF` (BFGS update of the Cholesky factor), `DPARCK`, `DV7DFL`, `DR7MDC`, small `DL7*`/`DV7*` kernels |
| `drmnh` | gradient and Hessian | 14 | 1,314 | `DG7QTS` (Moré-Hebden trust-region step), `DL7SRT`, `DL7SVN`, `DS7LVM`, `DD7DUP` |
| `drmnfb` | bounds, no gradient | 23 | 1,518 | `DS3GRD`, `DRMNFB` + everything in `drmngb` |
| `drmngb` | bounds and gradient | 21 | 1,339 | `DD7DGB` (bounded dogleg), `DQ7RSH`, `DH2RFA`/`DH2RFG`, `I7SHFT`, `DV7SHF` |
| `drmnhb` | bounds, gradient, Hessian | 23 | 1,736 | `DG7QSB`, `DS7BQN`, `DS7IPR`, `DG7QTS`, ... |
| all six + C glue | | 36 | 3,195 | |

Plus about 200 lines of `port.c` that matter for nlminb (`Rf_divset`, helpers, the loop) and the R wrapper.

## 3. The pieces

1. **Workspace and defaults.** `Rf_divset` (C) and `DV7DFL` set `iv`/`v`: `MXFCAL=200`, `MXITER=150`,
   `AFCTOL=0` (R turns off the absolute function test), relative tolerance about 1e-10, x tolerance 1.5e-8, and so on.
   Port the 1-based `iv`/`v` layout as-is. Keeping the layout is what makes unit-by-unit golden checks possible.
2. **Reverse communication.** Each driver returns with `iv(1)=1` (needs f) or `2` (needs g), and `>=3` means it has stopped.
   Port the loop of `port_nlminb`: `NaN` becomes `+Inf`, and the parameter is copied each step.
3. **Gradient options.**
   - No gradient: `DS7GRD`, Stewart's adaptive forward/central differences. This needs `DR7MDC` machine constants.
   - User gradient: `drmng`.
   - User Hessian: `drmnh` with `DG7QTS`.
4. **Bounds handling** (`*b` drivers): `DD7DGB` (bounded dogleg), `DQ7RSH` (QR update when the active set changes),
   `DS3GRD` (finite differences that respect the bounds), `DG7QSB` + `DS7BQN` (bounded Hessian step).
   metafor does not pass bounds (it uses transforms), so nothing in metafor's defaults needs this stage.
5. **Convergence and messages.** `DA7SST` decides the codes 3-6 (X / relative / both / absolute convergence)
   and 7+ (singular, false convergence, limits). Map them to R's `port_msg` text and `convergence` 0/1.
   metafor's `.chkconv` reads these.

## 4. Options and effort

| Option | What | Python | Julia | Notes |
|---|---|---:|---:|---|
| **A. Translate `drmnf` closure** (recommended first) | 17 units, 1,160 lines + `divset` + loop | 13-18 h | 9-13 h | covers every default metafor call |
| B. + `drmng`, `drmnh` | user gradient / Hessian | +6-8 h | +4-6 h | not used by metafor; needed only for a general `nlminb()` |
| C. + bounded drivers | `drmnfb/gb/hb` | +12-16 h | +8-11 h | needed for `selmodel(optimizer="nlminb")` only if bounds are passed (unclear; see Section 6) |
| Integration per language | replace the stand-in in `_fit_ls` / `MVLik.optimise` (and the Julia equivalents), rerun the oracle suites, record measured gaps | 3-5 h | 3-5 h | tighten tolerances where gaps close; never loosen |
| Alternative: compile `portsrc.f` (f2py/meson; Julia `ccall` of a built library) | | 4-8 h | 4-8 h | brings in a Fortran toolchain and binary wheels. Licence is compatible (GPL-2). Rejected as the default because the port is pure Python/Julia |

Basis for the rates: about 80-120 non-comment lines per hour for line-faithful translation of goto-heavy
Fortran with 1-based workspace arrays, including a golden test per unit. Julia goes faster
(1-based, column-major, `@goto`), assuming it is translated from the Fortran and not from the Python.
These are guesses until the pre-run test measures a rate.

Total for full parity in both languages: about 54-72 h (A+B+C+integration). Stage A alone in both: about 28-41 h.

## 5. Evidence gathered tonight (about 30 min, all in Python, no repo file changed)

Harness: `nlminb-probe/probe_drmnf.py` loads `libR.dylib` and `stats.so` from the system R 4.6.0
framework (read-only) through `ctypes`. It sets `iv`/`v` exactly as `Rf_divset` does and calls the exported
`_drmnf_` in a reverse-communication loop. This is a **test-time oracle only**: it can never be a runtime
dependency, because it needs an R installation.

- **Rosenbrock from (-1.2, 1):** harness par `0.99999999984156607, 0.99999999968563535`, objective `2.57279219753086e-20`,
  35 iterations, 45 function evaluations, code 3. R's `nlminb()` gives identical digits, iterations 35,
  evaluations 45 (function) / 74 (gradient), "X-convergence (3)". The result is bit identical.
- **Location-scale cases** (`nlminb-probe/ls_experiment.py`, output `ls_out.txt`). This swaps only the optimiser in
  `_fit_ls` and compares with the existing W2 oracle file at the suite's strict default `rtol 1e-8`, with the
  documented `OPT_GAP` overrides switched off **for the measurement only**:
  - `ls-norm` (the documented alpha2 -37.2/-34.9 vs R -24.2 gap): with drmnf, alpha2 = -24.16167684 vs R -24.16168301
    (rel 2.6e-7). Before, the relative gap was 0.445. `se.alpha` goes from 11.7x off to a relative 2.1e-2 gap (a flat direction).
  - These cases go to **0 failing quantities**: `ls-scale-int`, `ls-alpha-fixed`, `ls-intercept-F`, `ls-skiphes`.
    Near-clean (worst gap 1e-8 to 2e-7): `ls-ML`, `ls-scale-only-ML`, `ls-scale-year`, `ls-subset`, `ls-alloc`, `ls-att`,
    `ls-hesspack-pracma`.
  - What remains in most other ls cases is **only the scale-part standard errors** (`se.alpha`, `va`, `QS`,
    rel 1e-6 to 9e-4), with `alpha` and `beta` now matching. That points to a second, separate cause: the
    numerical Hessian (`numderiv_hessian`). nlminb does not fix it.
  - Not fixed: `ls-btt` (beta still 3e-5 off; cause unknown) and `ls-optimizer-optim` (R uses `optim` there, as expected).
- **rma.mv full fits** (`nlminb-probe/mv_experiment.py`, output `mv_out.txt`). There are 86 non-error cases that use the
  default nlminb, compared with the W5 oracle at the suite default (`rtol 1e-6`, `atol 1e-8`) with overrides ignored.
  Cases with no gap: **66 now, 78 with drmnf**.
  - Fixed: `berkey-UN`, `-HCS`, `-HAR`, `-UN-init`, `-UN-nochol`, `-UN-cvvc-*`, `-UN-opt-nlminb`, `R-mods`,
    `two-CS-DIAG`, `time-HCS-fix`, `time-HAR-mods`.
  - `sp-SPGAU` (a documented mismatch) drops from 21 failing quantities to 1 (rel 1.9e-6).
  - Unchanged: `time-UN`, `time-DIAG`, `time-AR`, `sp-SPEXP-2groups` (gaps of 1e-6 to 1e-4 that remain; cause not identified).
  - `two-UN-HCS` (a singular ridge) is still different.
  - `berkey-UN-nlminb-rel6` was not tested, because the harness falls back when `optcontrol` is set.
    Passing `rel.tol` into `v` is a small extension.
  - Not tested: `sp-SPLIN`, where R's nlminb errors. A faithful port should reproduce that error.

Labelling: the oracle JSON files are the project's existing W2/W5 oracles. Their headers say they were made with metafor
5.3-4; they were **not regenerated here**. The compiled PORT code is base R 4.6.0 `stats`, not metafor.

## 6. Which failing cases a port would plausibly fix

| Area | Plausibly fixed | Evidence | Not fixed |
|---|---|---|---|
| `rma.ls` (27 `ls-*` ids in `_GAP_IDS`, plus `ls-norm`) | the `alpha`/`beta`/`tau2`/ll gaps; `ls-norm` alpha2 | Section 5, measured | `se.alpha`/`va`/`QS` gaps (Hessian), `ls-btt`, optim-based cases; `link=identity`, `optbeta`, `randhet` (not implemented, not optimiser) |
| `profile`/`permutest` on `rma.ls` | refits that converge at a different point (Julia LS_ML ll -70.2 vs R -22.5; refit failures at extreme alpha) | inference: these are `rma.uni(scale=)` refits that use the same optimiser (PROVENANCE-W4-selmodel.md) | permutation counts that depend on R refit failures: plausible but unmeasured |
| `rma_mv` full fits (163 overrides in `w5_mv_tol_overrides.json`) | about 12 cases that become clean, and `sp-SPGAU` | Section 5, measured | `time-UN/DIAG/AR`, `two-UN-HCS`, non-nlminb optimisers (`ucminf`, `nloptr`, ...) |
| `selmodel` | **nothing in the current failures**: metafor's default is `optimizer="optim"`, `optmethod="BFGS"` (checked in the 5.3-4 private install) | `selmodel.rma.uni` source | it only makes `optimizer="nlminb"` available (currently "not implemented"). Whether that call passes bounds needs checking before deciding on Stage C |
| `rma.glmm` | maybe CM.EL/CM.AL (default `optimizer="nlminb"` in its control) | inference only | the UM.* gaps in `w6_known_gaps.json` go through the lme4/GLMM path and are probably unrelated |

## 7. PRE-RUN TEST (requires approval; estimate 2.5-3 h; Python only)

Goal: measure the translation rate and confirm that a pure-Python unit can match R's compiled unit **bit for bit**,
before committing 13-18 h to Stage A.

1. Build a golden harness on top of `probe_drmnf.py` that calls the exported PORT symbols in R 4.6.0 `stats.so`
   with the same inputs. Confirmed exported: `_da7sst_ _dd7dog_ _ds7grd_ _dl7upd_ _dw7zbf_ _dparck_ _dr7mdc_ _dl7ivm_ _dl7itv_ _dl7tvm_ _dl7vml_ _drldst_ _dv7vmp_ _dv7dfl_`.
   (`_dd7dgb_ _ds3grd_ _dg7qts_` are exported too, for later stages.)
2. Port the **leaf kernels plus `DD7DOG` plus `DL7UPD`/`DW7ZBF`** (about 280 non-comment lines: `DR7MDC`, `DV7VMP`,
   `DL7TVM`, `DL7VML`, `DL7IVM`, `DL7ITV`, `DRLDST`, `DW7ZBF`, `DL7UPD`, `DD7DOG`, `DV7DFL` + `divset`) into a new
   scratch module. Do not wire it into `src/`.
3. Golden checks, on simulated inputs only (seeded random vectors and SPD factors; no datasets):
   - each kernel: 200 random cases, `==` bitwise on outputs, plus identical `iv`/`v` side effects;
   - `DD7DOG`: Newton, Cauchy and dogleg branches each hit at least 20 times;
   - `DV7DFL`/`divset`: the whole `v`/`iv` vector equals the compiled result.
4. Report: lines ported per hour, any non-bitwise unit (with ulp distance), and a revised Stage A estimate.
   Go/no-go rule: if every unit is bitwise or within 2 ulp, and the rate is 80 lines per hour or more, proceed with Stage A
   (`DA7SST`, `DPARCK`, `DS7GRD`, `DRMNG`, `DRMNF`, the loop). Then the end-to-end golden checks:
   Rosenbrock and 20 seeded quadratics/logistic NLLs with iteration count, evaluation count, code and par bitwise against
   the harness, then the ls/mv experiments in Section 5 rerun with the pure port.
5. If the rate is below 50 lines per hour, re-plan around the compiled-Fortran alternative.

Julia follows the same steps after Python Stage A. The harness ports directly (`ccall` into the same `stats.so`,
test-time only).

## 8. Risks and open questions

- **Bitwise objective agreement.** `DS7GRD` differentiates the objective numerically, so R's stopping point depends on
  the objective's last bits. Section 5 shows that the Python likelihood lands within 1e-7 to 1e-8 of R in most cases,
  but not bitwise. Some flat-likelihood cases (`ls-norm` se.alpha, `two-UN-HCS`) will stay sensitive.
- The `se.alpha` (Hessian) gap is a separate, unported-detail issue. It should get its own short investigation
  (`numDeriv::hessian` settings in `.ll.rma.ls` vs `numderiv_hessian`).
- Keeping the current exact optimiser: after the port, metafor-py would match R's *early stop* instead of the exact optimum.
  That is the right default for parity. Whether to keep the BFGS+Newton polish as an opt-in option is the user's decision.
- `nlminb-probe/` contains the measurement scripts. They depend on the scratchpad `pytest` shim and on the R
  framework paths, so they are not part of the test suite.

## 9. Files

- This plan: `/Users/z3437171/metafor-work/metafor-py-m2/planning/overnight/NLMINB-PLAN.md`
- Probe scripts and outputs: `/Users/z3437171/metafor-work/metafor-py-m2/planning/overnight/nlminb-probe/`
  (`probe_drmnf.py`, `ls_experiment.py`, `ls_out.txt`, `mv_experiment.py`, `mv_out.txt`, `reach.py`, `reach_out.txt`)
