# py-argsweep-r2: kinds, tolerances and comparison rules, fixed before any r2 run (6 December 2026)

Redo of py-argsweep for its harness faults H1, H2, H3 (SPEC.md, "Changes from r1"). Kinds, tolerances, outcomes and
every rule are those of r1, copied below, with these changes, all written before any r2 run:
- Plot rows: R's trace is now recorded (H1); the rules for plot rows are unchanged.
- "What is compared", value rows: an R data frame or named list of vectors may be matched by one port array under
  the parent's name, compared column-major with the concatenated R elements (same type, same total length) (H2).
- The excluded element names apply at every level of the result (H3).
- A numeric difference that the jitter rule does not excuse stays a difference; there is still one tolerance per kind.
Not blind: the author knew the r1 result (383 of 784 argument rows matching; 283 plot rows not assessable) and read
its failure list. The R side of the plot rows was dry-run once with the corrected runner (traces not empty, no R
error); no port value was compared with it. R, the jitter rerun and the port are all run again once for r2. The
port source may have changed since r1 (other agents edit it); port-state.txt records the state at the r2 run.
In first-compare/ the port output (130 MB of JSON) is stored gzipped; SHA256SUMS lists the hash of the gzip file
and the hash of the uncompressed file.

The r1 text follows unchanged.

# py-argsweep: kinds, tolerances and comparison rules, fixed before any comparison (6 December 2026)

Truth: R 4.6.0 arm64 + metafor 5.3.4 (library /Users/z3437171/metafor-work/Rlib-5.3-4). This file and a
byte-identical timestamped copy (TOLERANCE.md.at-<time>) are written before the oracle run, the jitter run and the
port run of this folder. Nothing here, in spec.json, run_r.R, run_py.py, compare.py or the oracles is changed after
the first comparison. A harness fault found later goes into a new lane (py-argsweep-r2), not into this one.

Not blind in two declared ways. (1) While the spec was written, the R side of the rows was dry-run (ONLY=. Rscript
run_r.R, output out-r-only.json, deleted before the freeze) to remove rows where R stopped because of a mistake in
the row; the port's signatures were read. (2) run_py.py was smoke-run once with SMOKE=1, which writes only whether a
row raised and the exception text, no value, to find mistakes of the adapter (a wrong name of this lane's own
objects); its output is kept as out-py-smoke.json. A first smoke run was stopped after 16 minutes: the port's
`parallel="multicore"` path starts worker processes that import the runner, which then had no `__main__` guard
(guard added, per-row progress line added, per-row time limit set to 300 s on both sides; nothing else changed).
The smoke run showed 24 rows where the port raises (13 TypeError, 11 ValueError), none a NameError or SyntaxError;
their texts were not read. No port value was compared with an R value before this file.

## Kinds (typed per row in spec.json)

| Kind | Applies to | Rule |
|---|---|---|
| A | rows whose base call is closed-form (DL / HE / fixed tau2 fits, rma.mh, rma.peto, escalc, and what is drawn or derived from them) | abs(py - R) <= 1e-12 + 1e-10 * abs(R) |
| B | rows whose base call passes through an optimiser or an iteration (REML / ML rma.uni, rma.mv, rma.glmm, location-scale, selection models, profile, confint by profile likelihood, regtest, hc) | abs(py - R) <= 1e-8 + 1e-6 * abs(R) |
| S | print rows (`digits`): R `capture.output(print(x))` at width 80 against the port's `str(x)` | every line equal after stripping trailing blanks and trailing empty lines |
| T | whenever R stops, whatever kind was typed | the port must stop too. Whether the two messages are equal after whitespace normalisation is recorded (`text_equal`), not required |

One tolerance per kind; no per-row override. The kind is the base call's (a row that changes the fit to a
different class has its own typed kind). Strings inside a kind A or B row are held to equality after stripping
trailing blanks. Positions of NA must agree (NA and NaN are not told apart); the sign of Inf must agree.

## Outcome of a row (exactly one)

| Outcome | Meaning |
|---|---|
| matches | both run and every compared item agrees at the row's kind |
| differs | both run and at least one item disagrees; or only R stops (the port runs); or the port could not build a set-up object that R builds |
| rejected by the port | R runs, the port stops (cause: the argument is not in the port's signature, or another exception) |
| R also stops | both stop |
| not run | the argument has no language-neutral value (`cl`, a cluster object); typed in the spec, counted apart |

## What is compared

Value rows (`mode: val`). The result is walked on both sides into its atomic leaves, named by the path of element
names (lists, data frames and, on the port side, mappings and objects with attributes; depth 4). Dots and
underscores in names are the same (ci.lb = ci_lb).
* For a fitted model (rma.uni, rma.mv, rma.mh, rma.peto, rma.glmm, trimfill, robust, selmodel) only the elements
  typed in spec.json `fitq` are compared (coefficients, standard errors, tests, intervals, vb, variance components,
  heterogeneity statistics, k, p, m, method, test, dfs, ddf, yi, vi, slab, measure and the class-specific tests).
* For every other result all leaves of R's result are compared except the top-level elements in spec.json `exclude`
  (call, digits, fit, transf, formulas, time, data, control, optim).
* Every leaf R has must exist in the port under the same name with the same length and type (numeric or text) and
  equal values. A leaf only the port has is ignored. An R leaf of length 0 is skipped. An R numeric leaf that is all
  NA matches an absent port element. Dimensions and dimnames are not compared (a matrix is compared column-major).
  Factors are compared as text, logicals as 0/1.

Print rows (`mode: print`): rule S on the whole text.

Plot rows (`mode: plot`; forest, funnel, regplot, baujat, radial, labbe): the rules of py-w2-plot-data-legacy-r2
(its compare code is copied): R runs through trace-lib.R (copied unchanged), the port with draw=False.
1. The sequence of graphics primitives must be equal.
2. Every argument R recorded for a primitive must be in the port's record under the same name and equal (numbers by
   kind, strings by equality after stripping trailing blanks). An R argument that is NULL, an `expression(...)` or a
   function is not compared. An argument only the port records is ignored.
3. par("usr") after every plot() and at the end.
4. The returned value: every atomic field R returns must be present and equal.
This is how a cosmetic argument (col, pch, lty, cex, ...) is measured: by the arguments of the primitives it reaches.

Warnings are recorded on both sides, not counted. Text R or the port prints while a call runs (verbose, progress
bars) is discarded, not compared.

## Default-call rows

Each base call is also run with no argument changed (`<function>/<base>/(defaults)`; counted apart, not an argument
row). They change no outcome. Two annotations are computed from them by compare.py:
* `r_effect`: whether R's own result for the row differs from R's result for the default call. A row that matches
  with `r_effect` false shows that the port accepts the argument, not that it uses it as R does (for plot rows the
  graphics primitives are part of the result, so cosmetic arguments normally do have an effect).
* `as_baseline`: for a row that differs, whether every failing item (leaf name or primitive path) also fails in the
  default call of the same base. Such a difference is not specific to the argument. For a rejected row: whether
  the default call is rejected with the same message.

## R-noise (jitter) test

`JITTER=1 Rscript run_r.R` reruns every row with 1e-12 added to the first outcome value of every data set (bcg:
yi[1] and ai[1]; kon, ber: yi[1]; nor: m1i[1]; hart: x1i[1]; mcd: ri[1]). For a row that differs numerically,
compare.py records the largest gap between R and its jittered rerun and the largest gap between R and the port,
over the numeric items both share; `auto_noise` is true when the first is at least the second (and the second is
positive). Evidence for the classification only; it changes no outcome.

## Classification of rows that do not match (after the one compare)

port bug (includes: argument absent from the port, argument accepted and ignored, different result, different
structure of the result) / R numerical noise (jitter rule) / R fault (R stops with an internal error or returns a
wrong value, shown by a minimal repro) / harness fault (this lane's row, adapter or comparison), each with a minimal
repro. The port is not edited in this lane. Other agents edit the port source while this lane runs:
`git status -s` and the mtimes of src/metafor/*.py are recorded at run time (port-state.txt).

## Order of work

1. make_data.R -> data.json; make_spec.py -> spec.json; SPEC.md. 2. This file and its copy. 3. run_r.R (oracle),
then JITTER=1 (jitter oracle). 4. run_py.py once. 5. compare.py once; first-compare/ frozen with SHA256SUMS.
6. classify.py (annotations; no outcome changes), make_record.py, REPORT.md.
