# Four streams: independent check (2026-11-28, about 14:40 to 15:45)

I re-ran the claimed tests in both worktrees, read the source diffs against the R code, and recounted the
record files from the oracle files. Nothing was committed, stashed, deleted or installed. No tolerance or test
was changed. No dataset was bundled. Other jobs were editing `src/` and running tests during my runs (load
average 40 to 100), so every count is a snapshot of the working trees at that time.

Where R was used: metafor 5.3-4 from `/Users/z3437171/metafor-work/Rlib-5.3-4` (its dependencies come from the
user library), only to read R function source and to print two base-R results. Labels below follow the rule:
"R 5.3-4" only for output made by that install.

## 1. Test re-runs against the baselines

Baselines: MORNING-2.md section 3 and SUMMARY-3.md (Dropbox metafor-py, planning/overnight).
Python: repo venv (Python 3.14.8, NumPy 2.5.5), `tools/run_all_tests.py`, PYTHONPATH=src.
Julia: `test/port/run_all.jl`, except w6_glmm (see 1.3).

| Suite | Python today | Julia today | Baseline | Verdict |
|---|---|---|---|---|
| S1 | 84 pass | 296 pass | Py 84 | same |
| S2 | 37 pass | 612 pass | Py 37 | same |
| S3 | 30 pass | 432 pass | Jl had 1 old failure | Julia now clean |
| S4 | collection error (no matplotlib in venv) | 73 pass | not run | Python not tested |
| S5 | 15 pass | 18 pass | Py 15 | same |
| w2_genqm / w2_genq | 42 pass | 379 pass | new | as claimed |
| w2_rma | 404 pass, 5 fail | 403 of 409 | Py 401/8, Jl 403/409 | Python +3 (the GENQM cases), Julia same |
| w2_methods | 1293 pass, 2 fail | 1291 of 1295 | Jl 1291/1295 | as claimed |
| w5_mv | 8 functions pass | 194 pass, 4 fail | Jl 3 full-fit fails | see 2.6 |
| w6_glmm | 136 match, 198 known gap, 0 unmatched | 241 of 339 matched | Jl 241/339 | as claimed |
| r50, six suites, default oracle | 3 of 7 files fail | 2 of 6 files fail | | as claimed |
| r50, `METAFOR_ORACLE_SUFFIX=_r534` | identical failures and messages | identical counts | | as claimed |
| w4_influence (extra check) | 664 pass, 28 fail | not re-run | Py 692/0 | regression, see 3 |

r50 detail. Julia: containers_result_types 14 pass, 2 fail (cumul "data" slot, permutest names); fit_statistics
10 pass, 1 fail (rma_mv_ML fitted, gap about 2.6e-10 absolute); r_style frame and vector containers 86 of 86.
Python: containers_result_types 14 failing keys (consistent with 122 of 136); r_style 5 failing cases
(attr, colattrs, frame_attrs, frame_class, rclass; consistent with 17 of 22); fit_statistics rma_mv_ML fitted
2.9e-8.

### 1.3 A harness defect that hides three Julia suites

`run_all.jl` reports w6_glmm, w6_methods and w6_util as "ok" with **0 tests**. These three files run their
tests only when started as the main program (`abspath(PROGRAM_FILE) == @__FILE__`), and run_all includes them
instead. So any table made with run_all.jl shows these suites green whatever their state. I re-ran w6_glmm
directly: 241 matched, 35 unmatched, 49 R errors reproduced, 3 R errors not reproduced, 3 port errors, 5 not
implemented, 3 not run (339). Also note its single `@test` passes even with 35 unmatched cases.

## 2. Claims checked, stream by stream

### 2.1 R 5.3-4 oracle copies of the six r50 suites: correct

- I diffed every r50 JSON against its `_r534` twin. No number differs. The only differences are version and label
  strings, and one reporter text line naming the metafor version. The `_r534` generators set the private library
  first and `stopifnot()` that metafor 5.3.4 is loaded from it. The Python and Julia copies are identical.
- Test counts and failure messages are the same on both oracles in both languages.

### 2.2 Worked examples on R 5.3-4: correct (spot-checked)

- Spot check: rma-moderators-bcg I^2 is 71.9778010785549 in the R 5.3-4 output, and the page prints 71.98.
  The output files record the private library path. The two copies (Python and Julia sites) are identical.
- The outputs hold per-study yi/vi computed from dat.bcg (derived values, not raw rows). That fits the
  "no dataset rows" wording, but it is worth knowing.

### 2.3 Count records (docs-port/records/*.json): mostly correct, two are stale

I recounted from the oracle files:

| Record | Recounted | Verdict |
|---|---|---|
| escalc | 2491 cases, 2253 start `escalc(`, 612 of them R errors, G+H 244, overlap 6, 7 `attr(` G cases | matches |
| helpers / reshape | 1120 (218 errors, 65 warnings), 978 (176 errors, 587 warnings) | matches |
| influence | 446 cases, 61 R errors, rma.mv 58 (hatvalues 10, rstandard 10, rstudent 12, cooks 14, dfbetas 12) | oracle counts match; **Python result is stale**, see 3 |
| emmprep | 257 in file, 35 emmprep, 5 R errors (same ids) | matches |
| rma_glmm | 339 cases, 336 with data (282 fits, 54 errors), 3 without data (same ids) | matches; both languages' results reproduced today |
| rma_mv | 112 cases, 11 errors, 96 fixable, FE/EE = bcg-FE and kon-EE, 163 override keys | matches; **Julia result is stale**, see 2.6 |

The rma_mv flag is right: `full|sp-SPLIN-NM|G` has rtol 2.0 (measured relative gap 1.0, absolute 3.6e-7), which
switches that check off for a near-zero element.

### 2.4 farebrother and GENQM, Python: correct, and now checked against R

- `_farebrother.py` follows AS 204 statement by statement (checked branch by branch, including the odd-k start
  term erf(sqrt(z/2)) = 2*Phi(sqrt z) - 1 and the b(i)*a(m-i) convolution). `_GENQ_func` and the GENQM block in
  `rma_uni.py` match R's `.GENQ.func` and `rma.uni` (eigenvalues sorted decreasing, first k-p kept, the 0.5
  checks at tau2.min and tau2.max, the weights error). The confint genq block matches R's, including that R
  calls `uniroot()` with its defaults there.
- **The claim "no R values exist for genq confidence intervals" is no longer true.** The Julia stream made R
  references (CompQuadForm 1.4.4 with metafor 5.3-4). I ran the Python code against them: 36 farebrother cases,
  0 fault-code mismatches, largest P(Q > q) gap 1.0e-13; 48 GENQ/GENQM fits plus confint, largest relative gap
  7.8e-15 in tau^2 and 4.5e-14 in the CI bounds. Python therefore matches R here.
- Small wording difference: Python says "to use this method." where R says "to use this option." (raised in
  `confint()`, not in `_confint_uni`).

### 2.5 farebrother and confint genq, Julia: correct, one small deviation

- `_ruben` is a faithful AS 204 translation, and the GENQ_REF tests pass (379 of 379).
- Deviation: Julia's genq block passes `tol = con[:tol]` and `maxiter = con[:maxiter]` to `uniroot`; R uses
  uniroot's defaults there. The results are the same unless a user sets `control = (tol = ...)`.
- Provenance note: CompQuadForm came from a separate scratchpad library (`CQF_LIB`), not from Rlib-5.3-4. metafor
  itself came from Rlib-5.3-4, so "R 5.3-4" is fair for metafor, but CompQuadForm's origin is not recorded.

### 2.6 rma_mv record, Julia: stale by one case

The record says Julia passes 97 of 101 full fits and fails sp-SPGAU. Today Julia passes 98: the non-optimizer
groups give 81 pass, 1 fail (two-UN-HCS only), and the optimizer groups 17 pass, 2 fail (berkey-UN-nlminb-rel6,
kon-opt-nloptr). The likelihood layer is 93 of 94 (two-UN-HCS QM). sp-SPGAU most likely improved with the
rma_mv commit c3d8df9. That is an improvement, but the record should be updated.

### 2.7 Container fixes, Julia: correct against R

- Trailing space only for print.escalc: right. metafor's `.print.table()` uses `cat(x, "\n")`, and plain data
  frames do not.
- A blank line after every list element, nested lists included, and `chomp` instead of stripping all trailing
  newlines: both match R's print and `capture.output()`. The test change is stricter, not looser.
- `attr(x, "names"/"class"/"row.names")` and factor `colattrs` adding levels and class: match R.

### 2.8 Container fixes, Python: mostly correct, one bug found

- `reporter_rmd()` now runs the reporter checks first: matches R.
- **Bug in `_rformat.named_lines` (used by `NamedVec.format` and 1-d `RArray.format`)**: for a named character
  vector it left-justifies the values. R right-justifies them. R gives `'  "x" "yyy" '`; Python gives
  `'"x"   "yyy" '`. No current test covers it.
- The by-design record calls the 1.5e-8 to 7.3e-8 optimizer gaps (RmaLs, RmaMv, RmaGlmm, rma_mv_ML fitted)
  "test artifacts". They are real numerical differences at a tolerance tighter than convergence, so "known
  optimizer gap" would be the fairer word. Nothing was loosened, which is correct.
- The attr, colattrs and frame_attrs failures are a test-builder difference (the Python builder does not set the
  attributes R's generator sets). That stays a test defect until the builder is fixed.

### 2.9 rma.ls optimum and the nlminb plan: consistent, partly re-checked

- The two reports agree. The ls-norm optimum has no finite maximum, and R's -24.16 is where nlminb stops. The
  probe output (`planning/overnight/nlminb-probe/ls_out.txt`) shows the ctypes drmnf harness reproducing R's
  alpha2 to 2.6e-7, while se.alpha still differs by about 2 percent (the Hessian). mv_out.txt shows 66 to 78 clean
  of 86. Today's suites still show ls-norm failing in both languages (Python 5 w2_rma fails, Julia 6).
- Not re-checked by me: the 91 of 720 LSA6 permutation failures, the 3.4027 upper bound, and the hour estimates.

## 3. Regressions

1. **Python w4_influence: 664 pass, 28 fail; the baseline was 692, 0.** 22 are rma.mv rstandard/rstudent
   crashes (`TypeError: float() argument ... not 'dict'`): `w4_influence._digits()` calls `list(d)` on the new
   dict-valued `rma_mv.digits`, which yields the key names. 5 more are kon_mods dfbetas and cooks.distance cases
   whose values or NA pattern now differ, and 1 is the Python-against-Julia check. The influence record says 22
   fail (670 of 692), so it misses the 5 kon_mods cases. The cause of those 5 was not found. They are not from
   the four streams' diffs, which only touched docstrings in that file; rma_mv changes are the likely source.
2. None in the suites the four streams touched. The Julia S3 old failure is gone.

## 4. What remains

- Fix `_digits()` for dict digits and find the kon_mods influence change (Python).
- Make run_all.jl run the three `PROGRAM_FILE`-guarded suites (or call their `main()`), and give w6_glmm a test
  that fails on unmatched cases, so green means green.
- Fix the named character vector justification in `_rformat.named_lines`.
- Update records: influence (Python 27 oracle cases plus the cross-language test fail), rma_mv (Julia 98 of 101),
  and replace "no R values exist for genq CIs" with the Python match shown in 2.4.
- Still open from before: rma.ls ls-norm and the confint ls_REML cases, GENQ wording, cumul "data" and
  permutest names (Julia), R-class accessors and checksums (by design), the nlminb port decision (needs approval
  for the 2.5 to 3 hour pre-run test), and Python S4 and W3, which cannot run without matplotlib.

Scratch evidence (logs and tables): the `skeptic` folder in my session scratchpad,
`/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/skeptic/`.
