# PROVENANCE: W1 reshape group (to_long, to_table, to_wide, rcalc, blsplit, bldiag)

Source: R package metafor 5.3-4, pinned commit 0031b3e: `to.long.r`, `to.table.r`, `to.wide.r`,
`rcalc.r`, `blsplit.r`, `bldiag.r` plus the internal helpers they call (`.getx`, `.chksubset`,
`.getsubset`, `.make.unique`, `.equal.length`, `.all.specified`, `replmiss`, `.shorten`, `.psort`,
`.diag`, `.chkdots`). Licence: GPL-2.0-or-later (SPDX header kept; original code (C) Wolfgang
Viechtbauer). Port file: `src/metafor_port/reshape.py`; tests: `tests/port/test_w1_reshape.py`.

## Copied vs adapted
- The per-measure-family blocks of to.long and to.table are identical in their preprocessing in R
  (argument checks, subset, slab, drop00, add/to, NA handling); the port factors them into
  `_prepare` / `_slab_and_na`. Order of checks, error texts and warning texts follow R.
- to.long output branches (regular, vlong, MP*, MPORC/MPPETO, PR family, one-row families) and the
  column/row/dimnames defaults of to.table follow R line by line, including R's quirks: vlong is
  ignored for IRR/MD, `data.frame()` (check.names) for the MPRD/MPRR/MPOR vlong and ARAW appends vs
  `cbind()` elsewhere, numeric/character `append` handling (round, unique, range filter, pmatch).
- to.wide: charmatch partial matching, default `ref` (most common group, first level on ties),
  reordering with the reference last, `.shorten` for `comp`/`design`, make.names on `var.names`.
- rcalc: Olkin & Finn (1995) covariance, r-to-z (Steiger 1980), `upper`, `simplify`, `rowid`,
  `vnames`, `noid`, sparse results, `nfun` (min/harmonic/mean/function), formula interface.
- bldiag/blsplit: densified sparse input, 0x?/?x0 skipping, `order`, vcovmat class propagation;
  blsplit NA clusters give NA-filled blocks as in R.

## Python-specific conventions (documented deviations, not numerical)
- Data frames are `RFrame` (numpy/`Factor` columns, `None` = character NA); arrays/matrices are
  `RArray` (numpy subclass with `dimnames`, `cls`); sparse = `RSparse` (scipy CSC + dimnames + R class
  name); R lists = dict/list. `getOption("na.action")` is `reshape.OPTIONS["na.action"]`.
- NSE arguments take a column name (str, looked up in `data`) or an array. `subset`, numeric `append`
  and numeric `study`/`grp`/`grpvars` stay 1-based as in R.
- rcalc formulas are strings ('ri ~ var1 + var2 | study'); `bldiag(order=)` needs `order_called=True`
  when R's `order` argument was literally an `order(...)` call (R inspects the expression text);
  blsplit's `fun` may be a callable or the name of a numpy function, `args` a dict (named) or list
  (positional). `to_table` raises R's "unused argument (...)" `TypeError` for append/vlong/var.names.
- String sorting (`factor()` levels, `sort()`) uses an ICU-like collation approximation (punctuation <
  digits < letters, case-insensitive, lower before upper); it reproduces every oracle case.
- Sparse results from `rcalc(sparse=TRUE)` carry the R class name `dsCMatrix`/`dgCMatrix` as `RSparse.cls`.

## Test harness leniency (cannot be resolved from the JSON oracle)
- The oracle's `args` do not record R integer vs double. Pass-through (appended) columns and
  integer-valued results are therefore compared by value, and typeof integer/double are accepted for
  one another when the values are integral; logical all-NA columns are accepted as NaN floats.
  Everything else (strings, factor levels/codes, names, row names, column order, dim, dimnames, class,
  NA positions) is exact; numerics are compared at rtol 1e-10, atol 0.

## Result of the last run
978 oracle cases (176 expected R errors; each raises in the port, with R's message matched after
whitespace normalisation): 977 pass; 1 documented mismatch below. R recorded warnings in 587 cases
and the port emitted a warning in every one of them (text matches for the ones inspected); the port
emits no warning in any case where R emitted none.

## Unmatched case
- `to.wide-dd-all-onearm` (every study has a single arm): R's `do.call(rbind, ...)` receives only
  unnamed lists, returns a list-matrix, and the later `names<-`/`[[<-` calls produce a malformed
  27-element list (names `NA`, `.1`, `NA.2`, ...). The port returns the sensible wide data frame
  (second set of columns all NA). Measured gap: structure differs entirely (not a numeric gap).
  The test records it as KNOWN_MISMATCH.

## Not ported / notes
- `rcalc` with `rowid` passed by a user to a list call works, but the oracle only exercises it via the
  formula path. `to.wide` on a factor `study` with unused levels skips the empty groups (R would try
  to restruct an empty data frame); not in the oracle.
- No dependencies beyond numpy and scipy (scipy.sparse for sparse matrices).
