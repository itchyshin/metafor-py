# Misuse parity: R errors and warnings vs the Python and Julia ports

Date: 2026-11-28. Oracle: R metafor **5.3-4** from `/Users/z3437171/metafor-work/Rlib-5.3-4`
(R 4.6.0). Simulated toy data only (six studies; the same vectors in all three languages).

## Files

| File | Role |
|---|---|
| `tests/crosslang/errors_cases.R` | 129 misuse cases, each with meaning keys; records R's condition and self-checks that R's own message matches its keys |
| `tests/crosslang/errors_r_oracle.json` | R oracle (error text, warnings, kind, keys, call) |
| `tests/crosslang/test_errors_py.py` | Python test (pytest; `--dump out.json` prints a status table) |
| `tests/crosslang/errors_oracle_to_jl.py` | Converts the oracle to Julia source (the main Julia env has no JSON) |
| Julia `test/crosslang/runtests_errors.jl` | Julia test (`--dump out.tsv` writes a status table) |
| Julia `test/crosslang/errors_r_oracle.jl` | Generated oracle |

Cases cover escalc (30), rma.uni (30), rma.mv (19), predict (7), confint (10), influence (3),
forest (15) and vcalc (15): wrong or missing measure, missing vi, negative variances or counts,
mismatched lengths, NA handling, non-positive-definite or non-symmetric V, too few studies (k = 0, 1),
invalid method, test, struct, vtype and so on. Ten candidate calls on which R stays silent were dropped.

A case passes when the port raises (R error) or warns (R warning) and the text matches every key
regex (case-insensitive). Exact wording is not required.

## Result

| | MATCH | MSG_DIFF | SILENT | WRONG_KIND | NOT_PORTED |
|---|---|---|---|---|---|
| Python, first run | 110 | 15 | 2 | 1 | 1 |
| Julia, first run | 109 | 12 | 5 | 1 | 2 |
| Python, after fixes | 113 | 15 | 0 | 0 | 1 |
| Julia, after fixes | 114 | 12 | 0 | 1 | 2 |

The fixes moved Python's R29 (WRONG_KIND) and F09 and M12 (SILENT) to MATCH, and all five Julia SILENT
cases to MATCH. No other case changed status.

MSG_DIFF means the port did raise or warn, but with a message that does not carry R's meaning
(usually a raw `TypeError`/`MethodError`). These are usability defects, not silent results.

## Real bugs: the port returned a result where R errors or warns (all FIXED 2026-11-28)

Each row below now passes in `test_errors_py.py` / `runtests_errors.jl`. The fixes are listed after the table.

| Case | Port | R says | Port does | Minimal reproduction |
|---|---|---|---|---|
| R29 | Python | error: `missing value where TRUE/FALSE needed` | numpy RuntimeWarning only; returns a fit with `k=6`, `beta=[inf]`, `se=0.064` | `mf.rma(np.r_[yi[:5], np.inf], vi)` |
| R29 | Julia | error (as above) | no condition; returns `k=6`, `beta=[NaN]`, `se=[NaN]`, `tau2=NaN` | `rma(vcat(yi[1:5], Inf), vi)` |
| M12 | Python | warning: `Extra argument ('foo') disregarded.` | no warning; fit returned | `mf.rma_mv("yi", "vi", random="~ 1 \| study", data=D, foo=1)` |
| F09 | Python | error (`showweights` is not a logical; R fails in `match.arg`) | no error; returns a PlotData | `mf.forest(mf.rma(yi, vi), showweights="yes")` |
| E25 | Julia | warning: `NaNs produced` (log of a negative mean, ROM) | no warning; `yi[1]`, `vi[1]` silently `missing` | `escalc("ROM"; m1i=[-10.2, m1[2:end]...], m2i=m2, sd1i=sd1, sd2i=sd2, n1i=n1, n2i=n2)` |
| P09 | Julia | error: `Argument 'hetvar' must be a numeric vector.` | `hetvar` ignored; PredictRma returned | `predict(rma(yi, vi); hetvar="a")` |
| R26 | Julia | warning: `Argument 'att' only relevant for location-scale models and hence ignored.` | no warning | `rma(yi, vi; att=2)` |
| V06 | Julia | error: `No missing values allowed in 'cluster' variable.` | with NaN in `cluster` (the port's documented NA convention) returns a 6x6 V whose first row and column are all 0, so the first study's own variance is dropped | `vcalc(vi, [NaN, 1, 2, 2, 3, 3.0]; obs=1.0:6, rho=0.5)` |

Notes:
- V06 errors correctly with `missing` in place of `NaN`. The bug is the NaN path only, but NaN is how the
  Julia port carries NA in vectors (`src/port/rma_uni.jl` header), so users will hit it.
- R29 is arguably an R defect (an internal error instead of a clear message), but R refuses to fit and
  both ports return a meaningless model without saying so.
- Python E25 passes on a numpy `RuntimeWarning` (`invalid value encountered`), not a metafor warning.

### Fixes

| Case | Port | Root cause | Fix |
|---|---|---|---|
| R29 | Python | Python's `max(0.0, nan, 0)` returns 0.0; R's `max(0, NaN, 0)` returns NaN, so Python started Fisher scoring at tau^2 = 0 and never reached R's `if (any(tau2 + vi < 0))`, which fails on NA | `src/metafor/rma_uni.py`: `_rmax()` (NaN-propagating max) at the three `max()` calls in `_estimate_tau2`; `_negmarg()` reproduces R's `if (any(...))` (NA without a TRUE raises `missing value where TRUE/FALSE needed`) at the five unguarded checks, including `_QE_func`. The `!is.na(tau2)`-guarded check is unchanged, as in R |
| R29 | Julia | `NaN < 0` is false, so the same R check passed silently | `src/port/rma_uni.jl`: `_negmarg()` at the five unguarded checks (`_genq_func`, DLIT, Fisher scoring loop, post-convergence, `_QE_func`) |
| M12 | Python | `rma_mv(**ddd)` never ran R's `.chkdots()` | `src/metafor/rma_mv.py`: warns `Extra argument ('foo') disregarded.` for names outside R's allowed list |
| F09 | Python | `_forest.forest()` did not validate `showweights` | `src/metafor/_forest.py`: R's `match.arg(c("diagonal","rowsum"))` for strings, then `Argument 'showweights' must be a logical.` |
| E25 | Julia | `_log` maps negatives to NaN without R's warning | `src/port/escalc.jl`: `_logw()` (warns `NaNs produced` once per call, like R's `log()`), used in the ROM line only |
| P09 | Julia | `predict(::Rma)` swallowed `hetvar` in `kwargs...` | `src/port/uni_methods.jl`: R's numeric check; a numeric `hetvar` now raises `NotImplementedInPort` instead of being ignored |
| R26 | Julia | no `att` warning for non location-scale models | `src/port/rma_uni.jl`: R's warning when `att` is given without `scale` |
| V06 | Julia | `cluster`/`subgroup` NA check tested `missing` only | `src/port/vcalc.jl`: NaN also counts as NA, as it already did for `obs`, `type`, `time1`, ... |

Regression check after the fixes (one process at a time, 2 Julia threads):
- Python `test_s2_oracle`, `test_s3_oracle`, `test_bcg`, `test_dependent`, `test_r50_rmamv_stored_fields`,
  `test_tr_confint_rma_mv`: pass. `test_r50_fit_statistics` fails on `rma_mv_ML.fitted` (rel gap 2.9e-8);
  the only `rma_mv.py` change is a warning, so this is not from these fixes. `test_s4_oracle` (forest) could
  not run: matplotlib is not in the venv.
- Julia `run_all.jl` s1, s2, s3, w1_escalc, w1_escalc_methods, w2_genq, w2_mhpeto, w5_vcalc: 4464 pass.
  w2_rma (6 cases) and w2_methods (4 cases) fail identically with `_negmarg` swapped back to the old check,
  so those failures predate these fixes; w2_print fails on the same confint-ls cases plus `leave1out-int-exp`
  (not re-checked with the swap). w5_mv has 4 optimiser-convergence failures in `rma_mv.jl`, which these
  fixes do not touch.

Follow-ups not done here:
- Julia `_log` is used by many other `escalc` measures; any of them that can take the log of a negative
  value without an earlier `stop()` will still skip R's `NaNs produced` warning. Only ROM was changed,
  because another session is editing `escalc.jl`.
- Julia `predict(::Rma)` still ignores any other unknown keyword silently; R's `predict.rma` warns via
  `.chkdots()`.
- Julia `hetvar` itself is not implemented.

Data used in the reproductions (all three languages):
`yi = [0.12, 0.35, -0.05, 0.41, 0.22, 0.18]`, `vi = [0.02, 0.03, 0.025, 0.04, 0.015, 0.035]`,
`D = {yi, vi, study = [1, 1, 2, 2, 3, 3]}`, plus the `m1, m2, sd1, sd2, n1, n2` vectors in the test files.

## Over-strict: the port errors where R only warns

| Case | Port | R | Port |
|---|---|---|---|
| M12 | Julia | warning `Extra argument ('foo') disregarded.` | `MethodError` (rma_mv has no catch-all keywords) |

## Raised, but the message does not carry R's meaning

| Case | Port | R message | Port message |
|---|---|---|---|
| C05 to C09 | Python | e.g. `No such 'sigma2' component in the model.` | `TypeError: Argument 'object' must be an object of class "rma".` `mf.confint` does not dispatch on `RmaMv`; the internal `tr_confint_rma_mv.confint_rma_mv` gives R's messages, but is not exported |
| C05 to C09 | Julia | as above | `MethodError: no method matching _confint_uni(::RmaMv; ...)`; `confint` does not dispatch on `RmaMv` (`confint_rma_mv` needs a `refit` argument and is internal) |
| P06 | Python | `Cannot specify new moderator values for models without moderators.` | `TypeError` from `mf.predict(mv)`; `mv.predict(newmods=1)` gives R's message |
| I03 | Julia | `no applicable method for 'influence'` (rma.mv) | `FieldError: type RmaMv has no field weights` |
| R17 | Python | `Length of the 'subset' argument (2) is not of length k = 6.` | numpy `IndexError` |
| R22 | Julia | `... 'yi' argument is not numeric.` | `MethodError: no method matching AbstractFloat(::String)` |
| R25 | Julia | `Argument 'tau2' must be a scalar.` | `MethodError: no method matching isinf(::Vector{Float64})` |
| P03 | Julia | `Argument 'newmods' should only contain numeric variables.` | `Argument 'newmods' should be a vector or matrix, but is of class 'String'.` (close; key `numeric` missing) |
| P08 | Python | `2 arguments passed to 'exp' which requires 1` | `TypeError: return arrays must be of ArrayType` (`targs` passed as numpy `out`) |
| F01, F02 | Python | `Argument 'xlim'/'alim' must be of length 2.` | `TypeError: object of type 'int' has no len()` |
| F12, F13, F15 | Python | `textpos`/`olim` length 2; `header` logical or character | `TypeError: 'int' object is not iterable` |
| F08 | Python | `Argument 'annosym' must be a vector of length 3 (or 4 or 5).` | `TypeError: Unknown argument(s): annosym` (argument not supported) |
| F08 | Julia | as above | `BoundsError` |
| F09 | Julia | `showweights` not logical | `TypeError: non-boolean (String) used in boolean context` (raised; acceptable but not R's meaning) |
| F15 | Julia | `header` logical or character | `MethodError: Cannot convert Int64 to String` |
| V15 | Python | `... 'time1' argument is not numeric.` | `ValueError: could not convert string to float` |

Not ported (raise `NotImplementedInPort`, so not silent): F10 `predstyle="dist"` (both ports),
F05 vector `colout` (Julia).

## What this does not cover

- Only the eight function families named above; no rma.mh, rma.peto, rma.glmm, selmodel, robust,
  permutest or the plot functions other than forest.
- One toy dataset; conditions that depend on data size or optimiser behaviour (non-convergence,
  `tau2.max` too low, Hessian failures) are not exercised.
- Meaning is judged by keyword regexes, so a message can pass with a different nuance.
- Python ran without matplotlib (not in the venv), so `forest()` was called with `draw=False`; argument
  checks that live only in the drawing code are not exercised.
- The first run measured the ports as they stood on 2026-11-28 while other sessions were editing `src/`;
  only the eight silent bugs above were then fixed. MSG_DIFF and NOT_PORTED cases are unchanged.

## Re-run

```bash
Rscript tests/crosslang/errors_cases.R tests/crosslang/errors_r_oracle.json
```
```bash
python tests/crosslang/errors_oracle_to_jl.py /Users/z3437171/metafor-work/Metafor.jl-m2/test/crosslang/errors_r_oracle.jl
```
```bash
PYTHONPATH=src "/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python" -m pytest -q tests/crosslang/test_errors_py.py
```
```bash
cd /Users/z3437171/metafor-work/Metafor.jl-m2 && julia --project=. test/crosslang/runtests_errors.jl
```
