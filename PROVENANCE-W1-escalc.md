# PROVENANCE: W1 escalc-core (escalc(), all 90 measure codes)

Source: R package metafor 5.3-4, pinned commit 0031b3e: `escalc.r` (whole function) plus the internal
helpers it calls: `.getx`, `.chksubset`, `.getsubset`, `.make.unique`, `.set.digits`, `.chkddd`,
`.chkdots`, `.equal.length`, `.all.specified`, `.is.numeric`, `.expand1`, `.wmean`, `.convp2f`,
`replmiss`, `cmicalc`, `.chkyisize`, `.Fcalc`, `.rtet` (the last one is in `_rtet.py`, not changed).
Licence: GPL-2.0-or-later (SPDX header kept; original code (C) Wolfgang Viechtbauer).
Port file: `src/metafor_port/escalc.py`; tests: `tests/port/test_w1_escalc.py`; exports:
`W1-EXPORTS-escalc.txt`.

## Copied vs adapted
- Flow, argument order, defaults, check order and error texts follow `escalc.r` line by line: 90 measure
  codes (GEN through the `yi=` path; HR and HD have no code path in R and give R's
  `argument "vi" is missing, with no default`), all `vtype` codes, `add`/`to`/`drop00`/`correct`,
  `onlyo1`/`addyi`/`addvi`, `var.names` (-> `var_names`, with `make.names` repair and its warning),
  `add.measure` (-> `add_measure`), `append`, `replace`, `slab`, `subset`, `include`, `flip`,
  `digits` (partial matching, p-value digits >= 2), `cutoff`, `data=` and vector input, GEN with
  `yi`/`vi`/`sei`/`ni`.
- Post-processing order follows R: Inf -> NA (warning), NaN wipes both yi and vi, size check, negative
  vi -> NA, slab checks, include/subset/flip, then output assembly (append/replace/include rules, the
  `ni`, `measure`, `slab` attributes on the yi column, `yi.names`/`vi.names`/`digits` object attributes).
- The per-row `for (i in seq_len(k))` vtype loops are vectorised (`_vsel`); the R semantics of NA and of
  a `vtype` vector shorter than k (`missing value where TRUE/FALSE needed`) are kept in `_vtp`.
- `.Fcalc` (gsl hyperg_2F1) uses `scipy.special.hyp2f1`; where scipy returns nan (large c) the Gauss
  series is summed directly (`_hyp2f1_series`).
- `cmicalc`, `.convp2t`, `.convp2f` use `scipy.special.gammaln` / `scipy.stats`; R2F/ZR2F use
  `scipy.stats.ncf` and the same 1e5-point grid as R.
- RTET/ZTET call the existing `_rtet.rtet` (pilot port of `.rtet`, not modified).

## NA versus NaN
R's `NA_real_` is a NaN with payload 1954; escalc() depends on the difference (a finite yi with an NA vi
is kept; a NaN wipes both; `qnorm(NA)` is `NA`). The port uses `NA` (payload NaN, exported) for R's NA
and plain `numpy.nan` for R's NaN; `None` in inputs is converted to `NA`. scipy functions drop the payload,
so `_keepna` restores it (`_ndtr`, `_ndtri`, `_convp2t`, `_convp2f`). Caveat: arithmetic that creates a NaN
from non-NaN input (0/0) gives R's NaN as in R.

## Python-specific conventions (documented, not numerical)
- NSE arguments (`ai`, `slab`, `subset`, `include`, `flip`, `yi`, ...) take arrays, or a string naming a
  column of `data`. `data` may be a dict, an object with `.columns`/`.index`, a 2-d array, or an `Escalc`.
  `subset`, numeric `include` and numeric `subset` stay 1-based, as in R.
- The result is `Escalc` (not a pandas DataFrame): `obj["yi"]`, `obj.yi`, `obj.vi`, `obj.keys()`,
  `obj.row_names`, `obj.attrs` (digits, yi.names, vi.names, ...), `obj.col_attrs[yi]` (ni, measure, slab),
  `obj.measure`, `obj.ni`, `obj.format()` / `obj.print()`. Methods aggregate/summary/rbind/cbind are
  stubs here (another module owns them). Existing callers (`rma_uni`, `rma_glmm`) are unaffected.
- Dots arguments `onlyo1`, `addyi`, `addvi` are keyword arguments; any other extra keyword warns
  ("Extra argument(s) ... disregarded") as `.chkdots` does.
- The R once-per-session cache of "unusually large" warnings (`.metafor$yichecks`) is module state
  `_YICHECKS` (100 entries).
- Warnings: the port emits the R warnings via `warnings.warn`; the test records whether each oracle
  warning is emitted (180 case x message pairs, 0 missing; text matched on the first 25 characters).

## Oracle behaviour that looks like a bug in R and is reproduced
- `cutoff=` given: `.chkyisize()` uses `addtxt`, defined only when `cutoff` is NULL, so any call with an
  explicit `cutoff` and a value above it fails with `object 'addtxt' not found` (a ValueError here);
  with no value above the cutoff it passes silently (E-cutoff-large).
- `vtype` is accepted but ignored by many measures (the validation vector is global); `vtype = NA`
  errors with `Unknown 'vtype' argument specified.`.
- CLESN/AUCN with `ri` error with `Cannot find the object/variable ('qnorm(ai) * sqrt(2)') ...`.
- CLESCN/AUCCN with `di`/`ti`/`pi` demand `ri` (error text lists ri).
- OR (and OR2D*, MPORM) with `addvi = FALSE` and `vtype = "AV"` uses the adjusted `n1i`/`n2i` in the
  variance, as the R source does.
- A zero-padded `vtype` shorter than k leaves later rows NA and fails at `if (vtype[i] == ...)`; the port
  raises `missing value where TRUE/FALSE needed`.
- Test only: the oracle JSON turns Inf/NaN/NA into null and drops factors, row names and attributes; the
  harness restores them for the few cases that need it (F-GEN-Inf-yi, the `b4` row-names case, the yi
  `slab` attribute cases, the bin / dat.bcg globals, print width 200).

## Final status (shim: `PYTHONPATH=<shim>:src python3 <shim>/run.py tests/port/<file>`)
- tests/port/test_w1_escalc.py: 2198 passed, 56 failed (2253 oracle cases + 1 warning-coverage test).
  Escalc-method cases ([, $<-, cbind, rbind, summary, aggregate) belong to another agent and are not
  among these cases. 612 expected-error cases all pass (message compared whitespace-normalised).
- tests/port/test_s1_oracle.py: 84 passed (pilot unchanged in outcome). All other tests/port files: pass.

## Unmatched cases (all RTET / ZTET), measured gaps at rtol 1e-10 (not weakened)
All 56 failures are in the tetrachoric correlation, computed by the pre-existing `_rtet.py` (not edited:
it is outside this lane's ownership). Gaps measured against the oracle:
- RTET vi, data set with a near-perfect table (row with ai=2, bi=0, ci=5, di=15, r ~ 1): max rel 7.1e-2
  (actual 4.021e7 vs oracle 4.330e7; max abs 3.09e6); other rows ~5e-10 relative. Cases: A-RTET,
  A-data-RTET, 14 C-RTET-vtype-*, D-RTET-to-none-*, D-RTET-add-0, D-RTET-drop00(-to-all).
- ZTET vi: max rel 5.3e-10 (abs 1.35e-11): A-ZTET, A-data-ZTET, 14 C-ZTET-vtype-*, D-ZTET-to-none-*,
  D-ZTET-add-0, D-ZTET-drop00(-to-all).
- RTET yi: max rel 4.8e-10 (abs 1.56e-11), one of 8 elements: D-RTET-to-all/only0/if0all (add .5 and 1),
  D-RTET-explicit-add-0.5-to-only0; ZTET yi: 4.8e-10 (abs 1.56e-11), same cases.
Cause (inference, not verified in R): `.rtet` runs `optimize()` (tolerance ~1.2e-4) and a finite-difference
Hessian on a bivariate normal CDF; the port reproduces R's Brent/Nelder-Mead path but the BVU quadrature
differs from mvtnorm's in the last digits, and the optimiser path amplifies this to ~1e-10 (the near-singular
row amplifies it to 7%). Fixing it needs changes in `_rtet.py`.

## Not verified / limits
- Rendering of `print.escalc` is in `_print.py` (not mine); the six G-print cases pass with the oracle's
  width 200 (module constant `_print._WIDTH` is 80; the port does not take a width argument).
- Integer versus double typing is not tracked (all numeric columns are float64).
