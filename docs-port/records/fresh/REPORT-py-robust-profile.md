# Report: Python port, robust / profile / confint (variance components) / matreg / block-matrix helpers (3 December 2026)

Fresh run against R 4.6.0, metafor 5.3.4 (`/Users/z3437171/metafor-work/Rlib-5.3-4`; the R script stops if the version is not 5.3.4). Python: `/Users/z3437171/metafor-work/metafor-py-m2`, `PYTHONPATH=src`, Python 3.13.2. Nothing committed, no generator, `docs-port` or `src/` file touched; old records untouched. Everything is in `planning/w5/py-robust-profile/`.

## Result

450 R cases, 430 pass, 20 fail, 0 skipped (430 + 20 = 450). 78 of the 450 are R-error cases; the port also stopped with the same message (after whitespace normalisation) in 75 of them; the 3 others are items 1, 4 and 5 below. 589,629 numbers compared.

| group (proposed STRUCT key) | R cases | pass | fail | R errors (same text in port) | kind A / kind B cases | largest relative gap among passing value cases (A / B) |
|---|--:|--:|--:|--:|--:|---|
| robust (rma.uni and rma.mv; adjust TRUE, FALSE, Stata, Stata1, Stata2; digits; cluster by name; 14 uni models, 11 mv models) | 180 | 179 | 1 | 31 (30) | 144 / 36 | 8.9e-14 / 1.2e-11 |
| profile (rma.uni, rma.mv) | 57 | 55 | 2 | 6 (6) | 23 / 34 | 3.5e-12 / 1.3e-10 |
| profile_ls (rma.ls) | 10 | 7 | 3 | 1 (1) | 2 / 8 | none / 5.4e-8 |
| profile_sel (selmodel) | 12 | 7 | 5 | 2 (2) | 2 / 10 | none / 4.7e-9 |
| confint_varcomp (confint on rma.uni, rma.mv, rma.ls, selmodel) | 90 | 87 | 3 | 5 (5) | 21 / 69 | 3.1e-11 / none |
| matreg (fit, confint, predict, errors) | 65 | 59 | 6 | 23 (21) | 65 / 0 | 1.0e-10 (small values, passes through the atol term; absolute 8.3e-12) / none |
| reshape_blocks (bldiag, blsplit, vec2mat) | 36 | 36 | 0 | 10 (10) | 36 / 0 | exact / none |
| total | 450 | 430 | 20 | 75 of 78 | 293 / 157 | |

"None" for B or A means no passing value case of that kind in the family (or all gaps exactly zero). The largest absolute gap among passing kind-A cases is 9.7e-10 in robust, on a meat matrix entry of size about 1e4 (relative 8.9e-14).

Status the rule would give: reshape_blocks Measured (36 of 36; note the old key `reshape` also holds to_long, to_wide, to_table, rcalc, so the rule's weakest-member logic still needs the other lane). The other six have failures and would be Partly.

## Tolerance (stated before the run, in `spec.json` and `compare.py`; never changed per case)

- Kind A: |py - R| <= 1e-12 + 1e-10 |R|. For closed forms and iterations the port copies step by step: rma.uni fits, robust on rma.uni, robust on rma.mv with variance components fixed, matreg, bldiag, blsplit, vec2mat, confint(fixed=TRUE), rma.uni profile on a fixed xlim.
- Kind B: |py - R| <= 1e-8 + 1e-6 |R|. For results of optimisation or root finding: rma.mv estimates and everything built on them (robust and confint on estimated rma.mv fits, profile on rma.mv), profile on rma.ls and selmodel, profile with the default xlim, uniroot-based confint of tau2.
- NA positions and Inf signs exact; strings, counts, list names, matrix dimensions exact; errors: both stop and text equal after whitespace normalisation. Warnings are recorded (R warned in 27 cases, Python in 28, both in 27) and not counted.
- Non-vacuous: a 1e-9 relative change to one Python number (robust se, matreg vb) and a 1e-5 change to a confint bound were each flagged.

## Discrepancies (R is ground truth; none fixed or hidden, tolerance unchanged)

Failing cases by cause (20):

1. matreg: `level` is not validated (1 case, `matreg|err/level-bad`). R: `matreg(y="y", x="x1", R=Rc, n=100, level=190)` stops with "Argument 'level' must be between 0 and 100." Python returns a fit with NaN standard errors for the second coefficient and NaN interval bounds (tab columns se, ci.lb, ci.ub are NaN) instead of stopping (the code turns 190 into a negative tail probability).
2. matreg: nearPD on a badly conditioned matrix (2 cases, `R-n-nearpd`, `R-V-nearpd`; R matrix `Rbad` in `inputs.json`: Rc with entries 0.99, -0.99, 0.99 set among x1, x2, x3). R: first coefficient 47206194.9433061; Python 47206195.3346141 (relative 8.3e-9, kind A bound 1e-10). The coefficients are about 5e7 because the matrix is nearly singular; the gap is far above the bound. The nearpd-not-needed case (well conditioned) passes.
3. matreg: `x$F` has a different shape (1 case, `matreg|shape/R-n-F-full-vector`). R's `F` is the vector c(value, df1, df2) (3 numbers, named value, df1, df2); Python's `F` is the single statistic and the degrees of freedom are in `Fdf`. The value itself equals R's in all other matreg cases (compared as `F#1`, together with `Fdf`).
4. matreg: argument missing (1 case, `err/y-missing`). R: `argument "y" is missing, with no default`; Python: `matreg() missing 1 required positional argument: 'y'` (Python's own TypeError). A language-level message, listed because the rule asks for the same text.
5. robust: cluster name not found (1 case, `err/name-not-found`). `robust(x, cluster=nosuchvar)` on a fit made with `data=`: R "Cannot find the object/variable ('nosuchvar') specified for the 'cluster' argument."; Python "Cannot find variable 'nosuchvar' (no 'data' specified)." (a different message; the port says no data was given although the fit had data, while the 14 by-name cases on existing variables work).
6. profile on rma.mv with R returning NA (1 case, `mv/berkeyUN/tau2=2`; rma.mv UN model on dat.berkey1998, profile of tau2 component 2, 6 grid points). R gives NA for ll and beta at the second grid point (tau2 = 0.02235); Python gives ll 3.52818 and finite beta there. The other five grid points agree to better than 1e-6. R's optimiser fails at that point; the port does not. Not a port error, but not a match.
7. rma.ls profile (3 cases, `ls/bcg-scale-ablat/alpha=2`, `ls/bcg-mods-scale/alpha=1`, `alpha=2`): the default grid for alpha differs (R -0.180883767142939 vs Python -0.18087708994707608 at the first grid point, relative 3.7e-5; other case 6.1e-6): the xlim is derived from the confidence interval of alpha, which differs between the languages at about 1e-5 (the confint of alpha in the same model passes at 1e-6 in the cases that were run, so the gap is in the profile's own interval search). Kind B bound 1e-6.
8. selmodel profile (5 cases: `bcg-beta/tau2`, `bcg-halfnorm/tau2`, `hack-negexp/delta`, `bcg-logistic/tau2`, `bcg-logistic/delta`): gaps between 1.0e-6 and 1.9e-4 relative in the grid, in the beta rows or in the confidence-interval-derived grid endpoints (for example `bcg-halfnorm/tau2`: ci.lb R -1.35331955256195, Python -1.353490110724894, relative 1.3e-4). The selmodel fit is by an optimiser, so these gaps are the fitting tolerance, but they exceed the stated 1e-6.
9. confint on rma.mv UN model (2 cases, `mv/berkeyUN/tau2=2`: 8.0e-6 relative; `mv/berkeyUN/rho=1`: 4.2e-5 relative, R -0.59961861497333 vs Python -0.5996438535065994). Same cause as 7 and 8: profile-likelihood interval by root finding.
10. Three failures are my own error, not the port: `profile|err/mv/fixed-comp`, `confint|err/mv/fixed-comp` (rma.mv with one sigma2 fixed, the other profiled or bounded; relative gap 2.0e-9) and `matreg|err/cov-with-R-and-ztor-no-means` (relative 1.2e-10, absolute 8.1e-12). I named them `err/` and gave them kind A expecting an R error; R returns a result. They stay counted as failures because the tolerance kind was fixed before the run. The first two would pass under kind B.

Minimal reproductions use the fixed inputs: `inputs.json` holds the data and matrices; cases are in `spec.json` (search the id), R result in `out-r.json`, Python result in `out-py.json`, per-case reason in `compare-details.json`.

## What was NOT covered

- clubSandwich=TRUE (CR2, Satterthwaite, coef_test, conf_test, wald_test, vcov= options): the R package clubSandwich is not installed on this machine (not in `Rlib-5.3-4` nor in any R library on disk), and installing it needs a download I did not do. There is no fresh R case for it; the old 192-case record's clubSandwich share is therefore not re-measured and still stands only on the old oracle.
- profile options pred, blup, time and the plots (plot=FALSE throughout); profile on rma.mv structures other than UN (berkey), nested (kon, assink, bcg alloc/trial); no CS, HCS, AR, SP structures.
- confint for rma.glmm, rma.mh, rma.peto; confint with transf, targs, control.
- robust for rma.glmm and rma.mh (only the error path for rma.mh and rma.ls is run).
- print and summary text of any of these (the pilot recorded these elsewhere).
- matreg with a formula or a data frame (the Python signature takes y and x as names or indices; formulas are not in the call).
- Large inputs, other optimisers, `parallel`.
- Warnings text (counted separately, not compared).

## Harness faults found and fixed along the way (about a third of first failures)

(a) dict results for R lists (digits, blsplit), (b) matreg `tab` is a table of columns in Python and a matrix in R, (c) R's `F` shape (turned into item 3), (d) JSON of string vectors from jsonlite (nested arrays), (e) macOS `sed -i`. Runtime: R 200 s, Python 343 to 427 s (profile and confint on rma.mv are most of it); nothing needed Totoro.

## Minutes (wall clock, one agent, with model and tool latency)

About 50 in total: reading brief, pilot, STRUCT and ports about 12; inputs, harness and spec about 15; first run and triage about 10 (7 of them waiting for R and Python); second full run 9; comparator checks, record and report about 5.

## Files

`planning/w5/py-robust-profile/`: `export_inputs.R`, `inputs.json`, `build_spec.py`, `spec.json`, `run_r.R`, `out-r.json`, `run_py.py`, `out-py.json`, `compare.py`, `compare-details.json`, `make_record.py`, `record-robust-profile-py-fresh.json` (with the `struct_proposal_for_gen_py` block), `rerun.sh`, `rerun.log`. Re-run: `./rerun.sh` (about 10 minutes).
