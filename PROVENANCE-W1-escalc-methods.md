# PROVENANCE: escalc methods (W1 port, metafor 5.3-4, pinned commit 0031b3e)

File: `src/metafor_port/escalc_methods.py` (GPL-2.0-or-later; original R code Copyright (C) Wolfgang Viechtbauer).
Tests: `tests/port/test_w1_escalc_methods.py` (oracle `planning/w1/oracle-escalc.json`, groups G-methods and H-aggregate).

## Ported (faithful, from the R source)
| R | Python |
|---|---|
| `[.escalc` (methods.escalc.r) | `getitem_escalc` (`Escalc.__getitem__`) |
| `$<-.escalc` | `dollar_assign_escalc` (`Escalc.__setitem__`; in place, `None` removes) |
| `cbind.escalc` (with R's dispatch on the first argument) | `cbind_escalc` |
| `rbind.escalc` (+ rbind.data.frame row-name rules) | `rbind_escalc` |
| `summary.escalc` | `summary_escalc` |
| `print.escalc` (+ head) | `format_escalc` / `print_escalc` / `head_escalc` |
| `aggregate.escalc` | `aggregate_escalc` |
Helpers re-implemented: make.names, make.unique, .make.unique, .level, .get.digits, .chksubset, .psort, .applyolim, .anyNAv, .chkpd, data.frame row-name rules.

## How it attaches (escalc.py is not edited)
Extra state (row names, column attributes ni/slab/measure, digits, yi.names ..., class) lives in a private `Table`
stored as `x._meta`; it is built from the public `Escalc` fields if absent and re-synchronised if `x._cols` was changed.
Call `register_escalc_methods()` once (adds `__getitem__`, `__setitem__`, `__len__`, `__str__`, `format`, `print`, `head`,
`summary`, `aggregate`, static `cbind`/`rbind`); `unregister_escalc_methods()` undoes it. `new_escalc()` builds a fully
attributed object (used by the tests for the inputs).

## Result of the final run
237 oracle cases (G-methods 141 + H-aggregate 103 = 244, minus 7 skipped) + 3 helper tests: 240 passed, 0 failed.
Numeric tolerance rtol 1e-10 (nothing loosened); names, row names, column order, types/classes, attributes and print text exact.
Recorded R errors (45 in these groups) all raise ValueError with the same message. All 5 R warnings in these groups are emitted
(text matches; checked on the first 60 characters).

## Mismatches / limitations
1. `G-summary-GEN-no-attrs`: the R dump has `row_names_auto = FALSE` (internal compact-row-names flag), the port gives TRUE.
   Row names themselves ("1","2") are equal; every other summary case agrees (flag TRUE). Cause in R not identified
   (data frame built by `structure(data.frame(..), class=)` without any attributes). Excluded from the flag check only
   (`AUTO_EXCEPTIONS` in the test); all other fields of that case are compared.
2. 7 oracle cases skipped on purpose because they test `escalc()` itself (the other agent's file): G-attr-escalc-from-escalc-yi.names-union,
   G-attr-escalc-from-escalc-new-names-union, G-attr-escalc-from-summary-keeps-out.names, G-attr-ni-values-after-drop00,
   G-attr-ni-values-after-add, G-attr-ni-after-subset, G-attr-ni-after-include.
3. Input objects (eb, eb2, ebm, ebn, ag, ...) are rebuilt in the test from the oracle's recorded values and full dumps (the oracle does not
   store the attributes of the `args` objects); yi/vi/ni for `bin` and molloy2014 come from the pilot `escalc()`.
4. Conventions differ from R where Python differs: 0-based row indices (R's negative-index exclusion is not offered, use a mask);
   R's non-standard evaluation is replaced by a callable `f(columns_dict)` (rows, cluster, time, obs, V, subset) or a column name (str);
   `aggregate` `subset` keeps R's 1-based semantics; `$<-` mutates in place (use `copy_escalc`).
5. Not covered by the oracle and not ported: `drop=TRUE` with a single row and several columns (R returns a list; raises NotImplementedError);
   rbind with a non-escalc first argument (treated like rbind.escalc); factor level handling in rbind is minimal; `print` colour styling.
6. `print` takes `width` (R `getOption("width")`; the oracle was recorded at 200) plus `row_names`, `right`, `max`.
