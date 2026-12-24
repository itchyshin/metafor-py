# Phase 1 report: Python, influence diagnostics and bias tests (2026-12-03)

Fresh run against R 4.6.0, metafor 5.3.4 (`/Users/z3437171/metafor-work/Rlib-5.3-4`; every R script asserts the version). Nothing committed, no generator, src/ or old record touched. Files are in `planning/w5/py-influence-bias/`.

## Files
| file | what |
|---|---|
| `make_influence.R`, `make_bias.R` | R side (copies of the W4 case lists, outputs renamed) writing `oracle-influence-fresh.json`, `oracle-bias-fresh.json`; logs `make_*.log` |
| `run_influence.py`, `run_bias.py` | Python runners (adapted copies of the two tests in the worktree, with every per-case tolerance override removed, error text compared in full, and a main loop); outputs `out-py-influence.json`, `out-py-bias.json` |
| `print_spec.json`, `run_print_r.R`, `run_print_py.py` | new print group: 47 cases, R `capture.output(print(x))` at width 80 against Python `str(x)`; `out-r-print.json`, `out-py-print.json`, `compare-print.json` |
| `make_record.py` -> `record-influence-bias-py-fresh.json` | record (counts computed from the outputs, including the `struct_proposal_for_gen_py` block); `gap_summary.py` gives the gap table below |

Re-run: `Rscript make_influence.R; Rscript make_bias.R` (25 s and 150 s), `Rscript run_print_r.R`, then from the worktree with `PYTHONPATH=src MPLBACKEND=Agg` run `run_influence.py` (7 s), `run_bias.py` (50 s), `run_print_py.py`, then `make_record.py`.

## Tolerance (written before the run, one per quantity kind, never loosened)
Numbers: |py - R| <= 1e-12 + 1e-10 |R|. NA positions exact. Strings, flags, ids exact (the bias comparer ignores case, for TRUE/True). Errors: both stop, text equal after whitespace normalisation and quote unification. Printed text: identical line by line after trailing blanks and outer empty lines are removed. Warnings are recorded, not counted. The old suites had overrides up to 1e-4 (rma.mv re-estimation, vif for rma.ls and rma.mv, ht-k2 at 0.1); they are gone, so those cases now show up as failures. Non-vacuous check: a 1e-9 relative change in one value is flagged by both comparers.

## Counts (they add up: passes + failures = R cases)
| group | R cases | of which R errors | pass | fail | R errors with same text in Python | largest gap among passing cases |
|---|--:|--:|--:|--:|--:|---|
| influence (hatvalues 40, weights 30, rstandard 56, rstudent 43, influence 23, cooks.distance 29, dfbetas 27, leave1out 84, cumul 114) | 446 | 61 | 409 | 37 | 57 | rel 7.3e-11 (rstandard); every other passing case is within abs 1e-12 of R |
| bias (trimfill 103, regtest 101, ranktest 37, fsn 116, tes 97, hc 41, hettest 52, vif 56) | 603 | 51 | 591 | 12 | 51 | rel 6.1e-11 (regtest) |
| print (leave1out, cumul, influence, rstandard, rstudent, dfbetas, trimfill, regtest, ranktest, fsn, tes, hc, hettest, vif) | 47 | 1 | 47 | 0 | 1 | text identical |
| total | 1,096 | 113 | 1,047 | 49 | 109 | |

Failures by function: influence: hatvalues 2, weights 2, rstandard 2, rstudent 9, influence 2, cooks.distance 11, dfbetas 9, leave1out 0, cumul 0. Bias: hettest 1, vif 11, the rest 0.
Sensitivity only (not used for any count): at rtol 1e-8 influence passes 424 and bias 595; at 1e-6, 433 and 596. The remaining failures at 1e-6 (13 and 7) are real differences or optimiser-limited fits (below).
Note: bias `trimfill/regtest/...` are counted for `rma.uni` fits and raw vectors, plus the rma.mh and rma.peto objects in the bias oracle; hettest bootstrap cases use a shared seed (port RNG against R's).

## Discrepancies (R is truth; none hidden, none fixed)
Influence, 37 failing cases in five groups:
1. Error text on `na.fail` (4 cases: `NA_REML` and `NA_mods`, `hatvalues(type="matrix")` and `weights(type="matrix")`). Repro: `dat <- escalc(...); dat$yi[3] <- NA; f <- rma(yi, vi, data=dat); options(na.action="na.fail"); hatvalues(f, type="matrix")`. R: "error in evaluating the argument 'x' in selecting a method for function 'as.matrix': Missing values in results." Python: "Missing values in results." Both stop; the text differs (R wraps it). 
2. rma.uni with the uncentred `year` moderator (7 cases, model `REML_mods`, `mods = ablat + year`: rstandard marginal and conditional, rstudent, influence, influence btt=2, cooks, dfbetas). Fit itself matches R (beta rel gap <= 8.1e-12, tau2 4.8e-12); the diagnostics differ by abs 6.4e-9 at most (rel 6.8e-8 where R's value is near 0). Cause consistent with the badly conditioned X'WX (year about 1970); not investigated further.
3. rma.mv with `reestimate=TRUE` (rstudent, cooks, dfbetas, with and without cluster; 6 cases on `kon`, 7 on `kon_mods`, 7 on `berkey` with cooks btt=2): each refit is optimised by the port's own optimiser; max abs / rel gap: kon 4.4e-8 / 2.0e-6, kon_mods 1.2e-5 / 3.1e-3 (one value near 1e-3), berkey 2.0e-8 / 6.5e-7. Not the likelihood: see item 4.
4. rma.mv `reestimate=FALSE` on `kon_mods` (6 cases; port model has variance components fixed at R's estimates, harness choice): max abs 5.7e-11, rel 1.2e-5 on a value near 1e-6. Same ill-conditioned `year` as item 2.
Bias, 12 failing cases:
5. `hettest`, k = 2 (`ht-k2`). Repro: `hettest(c(0.2,0.5), vi=c(0.04,0.09), test=c("score","lrt","wald"), boot=FALSE, progbar=FALSE)`. R statistic[1] (score) = 0.05085059172; Python 0.05301153671 (rel 4.3e-2; p 0.8216 against 0.8179). lrt and wald (0, 0) agree. A real difference at the edge of the domain.
6. `vif` on rma.ls fits (`ls1` x3, `ls2` x4 cases): the model is fitted by the port's location-scale optimiser; gaps rel 7e-7 to 5.8e-6 (beta part of ls1, alpha part of ls2), table se rel 2.8e-9.
7. `vif` on rma.mv (`mv2` table se rel 3.3e-10; `mv2` and `mv2ml` with reestimate=TRUE up to 9.8e-10) and `vif-bcg2DL-table` (table estimate rel 2.9e-10, DL fit with moderators). Small gaps just above the 1e-10 tolerance.
Warnings (not counted): R warned in 15 bias cases; Python's warnings match in 12; missing in `tf-egger-Q0-none`, `tf-egger-Q0-right`, `hc-zero-vi`. Python warned where R was silent in 0 cases.

## Harness decisions worth knowing
- rma.mv cases without re-estimation (hatvalues, rstandard, `reestimate=FALSE`) use port models with variance components set to R's estimates, as in the old suite; with `reestimate=TRUE` the port uses its own REML fit.
- Not a harness fault: all 446 + 603 + 47 cases ran; none skipped. `hc-zero-vi` (R stops inside `rma(method="DL")`) is now counted: the port's model build raises, and the text must match.

## NOT covered
`plot_infl`/plot data and cumul/forest plot data (no recorded plot trace here), print of rma.mv influence, print `digits=` options, `time=TRUE`, `progbar`, `vif(sim=TRUE)`, rma.mv with `W`, `R`, `sparse` or a second inner|outer term in influence, rma.ls and rma.glmm in influence, `na.action` paths other than the dedicated NA cases, `tes` with `progbar`. Print group has 3 to 5 cases per function on bcg, hackshaw1998 and egger2001 only. Input specs are the W4 case lists (the R numbers are new), so these inputs overlap the old suite's; the value of the fresh run is the removed overrides and the full-text error check.

## Time
About 20 minutes of work from the first command (R oracles 3 min, harness adaptation and reruns 8, print group 4, sensitivity and record 5), including model latency. No run needed Totoro.
