# py-optmv-16dec: py-ucminf-16dec and py-nlm-16dec merged onto py-merge-c-16dec (17 Dec 2026). NOT published, NOT pushed.

Estimate stated: 2 to 3 h (stop at 4); actual about 1.5 h, most of it the two regression runs (17.6 min each, machine load average 65 to 70). No overrun.
Ref `py-optmv-16dec` (see the end for the sha); scratch clone `scratchpad/py-optmv-a1` (branch py-optmv-16dec), base clone `py-optmv-base` (afcfe53d), labels clone `py-optmv-lab` (not in the ref). m2 worktree untouched (a ref is fetched into it, nothing else). rma_uni.py not touched.

## Merge
Base py-merge-c-16dec afcfe53d. Step 1: merge py-ucminf-16dec (560ba27a): clean (9cff514f). Step 2: merge py-nlm-16dec (0d70d738): conflicts in src/metafor/_mv_optim.py (2 spots) and src/metafor/rma_mv.py (1 spot), as both notes predicted. Resolution (61cdb3e2), no behaviour change to either:
- `_mv_optim.optimise`: the `if optimizer == "ucminf"` block and the `if optimizer == "nlm"` block both kept, verbatim from their refs; both scipy BFGS stand-ins removed (each ref removed its own).
- `rma_mv.py`: stand-in warning condition `not in ("nlminb", "ucminf", "nlm")`; comment lists the controls of all four optimisers.
- Check: `git diff py-nlm-16dec HEAD` on those two files is the ucminf block, its stand-in removal and the condition only; `git diff py-ucminf-16dec HEAD` likewise is the nlm side. Every other file of the two refs is unchanged by the merge (the diff of the merge against py-ucminf-16dec in src also shows the c-merge files that ucminf does not have, as expected).

## Full regression (the 87-file list of py-nlm-16dec/logs/mvfiles.txt, copied to logs/mvfiles.txt; plus the 4 new test files for the merged tree)
.venv Python 3.14.8 (pytest, one process per tree, the two trees at the same time), PYTHONHASHSEED=0, OPENBLAS_NUM_THREADS=1, --continue-on-collection-errors, R_LIBS_SITE= R_LIBS=Rlib-5.3-4.
- base afcfe53d: 24 failed, 8832 passed, 9 skipped, 13 xfailed, 10 errors (17:38).
- merged 61cdb3e2 (87 files + tests/test_ucminf_r.py, test_rma_mv_ucminf.py, test_nlm_r.py, test_rma_mv_nlm.py): 24 failed, 8885 passed, 9 skipped, 13 xfailed, 10 errors (17:41).
- The sorted FAILED/ERROR lines (34 each) are identical (logs/fail-base.txt vs fail-new.txt, diff empty). The 53 extra passes are the four new files. No pass-to-fail. The 10 errors are collection errors from the missing matplotlib in .venv (same on both). This also covers the nlm lane's last fix (the MetaforWarning category), whose full list was not rerun there: test_w5r12_result_types.py passes in the merged run.
- Python for the record runs below: .venv 3.14.8 as well. (The ucminf lane's bt harness used miniconda 3.13.2; not rerun here: the merge touches only optimizer="ucminf"/"nlm" in rma_mv, and the bt harness holds no rma_mv optimiser cases that reach them beyond what the 87-file list covers.)

## Live-R check of every rma_mv optimiser case (records/fits-mv-optimizers; the 14 cases of fits_mv; spec, inputs, run_py, compare, run_r are byte copies of the nlm lane's, comparator and tolerances unchanged; R 4.6.0, metafor 5.3.4 from Rlib-5.3-4, live run again: out-r.json)
Failing first: base afcfe53d 8 pass, 6 fail (nlm, ucminf, nloptr, hjk, nmk, mads). Merged: **10 pass, 4 fail**; nlm FAIL to PASS (maxrel 0, was 6.2e-7 in the compare table, 1.7e-6 on pval), ucminf FAIL to PASS (both stop with R's text, convergence = 4). No pass-to-fail. Files: run-base/, run-new/ (out-py.json, compare-details.json, logs).
Still failing, with class under the EXISTING rules (R1 to R4 as in docs-port/gen.py SETASIDE_RULES; no rule extended):
| case | what differs | R1 test (20 seeds, existing rule) | class | hours |
|---|---|---|---|---|
| nloptr | stand-in value vs R's NLopt BOBYQA: beta rel 5.0e-5, se rel 4.9e-4 | R moves at most 5.4e-11 (beta), 4.6e-10 (se), 2.9e-9 (pval) over seeds 1 to 20 (jitter/analyse.out), far below the gap: R is stable, so NOT R1 | needs port of nloptr (NLopt 2.10.1 BOBYQA): NOT approved, not done. NOT R2 (R works) | 9 to 12 (py-optports-16dec/PLAN.md) |
| hjk, nmk, mads | recorded R run has no dfoptim: R's error "Please install the 'dfoptim' package to use this optimizer."; the port says "not implemented" | with dfoptim installed (Rlib-dfoptim-16dec, records/fits-mv-optimizers/dfoptim-variant/out-r.json) R fits all three; over 20 seeds R moves at most 2e-12 (hjk), 2e-12 (nmk), 9e-9 pval / 1.4e-8 ci.lb (mads) (jitter/dfoptim/): stable, NOT R1; and there is no Python value to compare | needs port of dfoptim (hjk, nmk, mads): NOT approved, not done. NOT R2 under its wording: a missing package in the oracle library is not a fault of R, and with the package R's behaviour is a working fit | 4 to 8 for the three, with the install of dfoptim (PLAN.md line 174) |
I did not make the port say R's "install dfoptim" text: that would pass the case by pretending a package is missing, not by matching R's fit. An owner ruling on that is a separate question.
Other rma_mv optimiser users: rma.ls (rma_uni.py, another lane) still has stand-ins for nlm/ucminf/others; `_nlm.nlm` is a drop-in there (nlm lane notes). Not touched.

## Names that flip (labels-only gen.py, existing rules only)
labels/: record-r7f-fits.json (new; copy of record-r7-fits.json by make_r7f_fits.py: mv group 158 to 160 passed, 6 to 4 failed, r_errors_same_text 26 to 27, total 1253 passed, the nlm and ucminf failure entries removed) and a one-line `_F['fits']` change in a scratch clone (fresh_records-labels-only.patch; not in the ref). Base re-derived first in the same clone: 297 names, Measured 265, Partly 32, identical to labels-16dec-merge-c2.json (label-diff-base-vs-mergec2.tsv header only). With the record: Measured 265, Partly 32; label-diff.tsv has no rows. **No name flips. rma_mv stays Partly matches R** (the group "rma_mv fits (nested, crossed, CS/...)" has 4 failing cases: nloptr, hjk, nmk, mads; its other groups have none). To flip rma_mv: close nloptr (port, 9 to 12 h) and hjk/nmk/mads (port, 4 to 8 h) or a set-aside ruling that the rules do not give today; both need approval.

## Files
patches/ (merge patch), py-optmv-16dec.bundle (afcfe53d..ref), records/, jitter/ (jitter_r.R, 4+1 result JSONs, analyse.R, analyse.out), labels/, logs/.
Rules kept: no tolerance, oracle, harness, existing record or pinned file edited (new files only); no rm -rf; no push, no publish; no docs overlay; commits only in the scratch clone.
