# PROVENANCE: helpers group (Python)

Faithful port of metafor 5.3-4 (commit 0031b3e, GPL-2.0-or-later; all files keep the SPDX header and credit the R source):
all 58 `transf.*` functions (`transf.py`), `conv.2x2`, `conv.delta`, `conv.wald`, `conv.fivenum` (`conv.py`),
`fmtp`, `fmtp2`, `fmtt`, `fmtx` (`fmt.py`), `replmiss`, `dfround` (`helpers.py`). Shared R emulation lives in `_rhelp.py`.
Public names (and the module each lives in) are in `EXPORTS-helpers.txt`: `transf_*` in `transf`, `conv_*` in `conv`,
`fmt*` in `fmt`, `replmiss`/`dfround` in `helpers`, `NamedVector`/`RDataFrame`/`RStrVec`/`RFactor`/`RMatrix` in `_rhelp`.
`transf.py` was rewritten (pilot had 6 functions); the pilot behaviour of those 6 is unchanged (`test_s1_oracle` 84/84, `test_s2_oracle` 37/37).

## Test result (final run)

`tests/port/test_helpers.py` runs every one of the 1120 oracle cases (218 expected R errors included): **1120 pass,
of which 1 is a documented known mismatch** (below) that is run and reported but does not fail the suite. Numeric tolerance
is rtol 1e-10, atol 0 (not weakened). Error messages match R's text in all 218 error cases. Names, row names, column order,
factor levels, dimnames, classes, frame attributes and column attributes are compared strictly (same key sets).

## Unmatched

1. `conv.2x2-diag-inconsistent-stats` (`sens=.9, spec=.2, ppv=.1, npv=.2, ni=200`, default `method="optim"`).
   R gives `ai,bi,ci,di = 22,175,2,1` (optim par 0.88949, 0.003984, 0.11051; value 0.038677; 66 function / 12 gradient calls);
   the port gives `27,167,5,1` (value 0.040651; 1038 function calls). Gap: ai 5, bi 8, ci 3, di 0 cells. The first 24 objective evaluations
   are bit-identical to R; the paths then split at the second BFGS update, where `s'y` is tiny so 1-ulp differences in the
   update are amplified. R's arm64 build fuses multiply-adds; I emulate the fusions I can infer (see below) but no
   combination of the nine fusion sites I tried (all 512) reproduces R's later path. Every other optim/search/simple case (8+) matches.
2. Warning not emitted: `conv.delta-warn-vi-name-se`. R's `.chkviarg(mf$vi)` inspects the *deparsed argument expression*
   (`vi = sei`); the port receives the array, so it cannot warn. All other 64 R warnings are emitted by the port; the port
   warns in no case where R does not (test prints this tally; text is not compared).

## Reproduced R quirks (from helpers-COVERAGE.md and found while porting)

transf.*
- `.mode` functions with `tau2 == 0`: `sapply` over `xi` with `return(f(xi))` gives an n x n matrix; `c()` flattens it to n^2 values (the whole vector repeated n times).
- `.int` bounds `max(0, xi - 10*tau)` / `min(.., xi + 10*tau)` (iarcsin, iahw, iabt) are computed over the whole vector: one NA in `xi` makes every bound NA, so every element is NA.
- `iarcsin.int` and `iprobit.int` recompute `tau <- sqrt(targs$tau2)` from the unclamped `tau2`; `mapply` recycles `lower`/`upper`.
- `.chktargsint`: length > 3 error; a named vector is split by names starting with t/l/u; an unnamed vector is named tau2, lower, upper; elements must be scalars; `$` partial-matches list names; tau2 must exist and be >= 0.
- `exp.int` is the analytic `exp(xi + tau2/2)`; `ilogit.mode` uses `seq(0,1,length=1e5)`, the unique-sign check on `diff(ys)` and `uniroot` on [0,1] whose end values are +-Inf (R's C code then works with +-DBL_MAX; reproduced).
- `lnortord`/`lnortorr` with NA in `pc`: base-R error "missing value where TRUE/FALSE needed" (three-valued `||`).
- `ipft.hm` with a non-list `targs`: error "object 'ni' not found"; missing function arguments give 'argument "ni" is missing, with no default'.
- Warnings: "NaNs produced" is emitted where R's own math functions emit it (e.g. `sin(Inf)`, `qnorm` outside [0,1], `sqrt` of a negative) and not where R's `^` silently returns NaN.

fmtp / fmtp2 / fmtx / fmtt
- `fmtp`'s argument is `equal` (not `eq`); `digits` is `max(digits, 1)` over the whole vector.
- `fmtp2` does not reject a length-3 `cutoff`; it uses the two smallest sorted values.
- `fmtp2` and `fmtx(add0=FALSE)` use `gsub("0.", ".")` / `gsub("0\\.", ".")` on every occurrence.
- `fmtx`: `drop0ifint` acts only when `digits` is an R integer (`2L`; Python `int`, so the default `digits` is the float `4.0`); `thresh` needs a scalar `x`; `width = digits + addwidth`; matrix/data frame input is formatted column by column with `.expand1(digits, ncol)` (too-short `digits` gives "subscript out of bounds").
- `fmtt`: a 2-element `digits` is renamed to test/pval whatever its names; a 3-element one needs both names; `call=TRUE` returns the deparsed `paste(...)` call (class `RCall`, a `str`).
- `formatC(format="f")` of R 4.6: width defaults to `digits + 1`, `width = 0` becomes `digits`, non-finite values are padded to a common width (' NA', ' Inf'), negative `digits` becomes 6, `digits` of length > 1 errors with "the condition has length > 1", `drop0trailing` follows `prettyNum`.
- R >= 4.0 `round(x, digits)` (candidate-based algorithm of nmath/fround.c); fuzz-tested against R on 9401 values with 0 mismatches.

conv.*
- `conv.2x2`: `replace="complete"` assigns `ci[!is.na(ci)]` to the third column (R quirk): an NA in `ci` gives "replacement has 4 rows, data has 5". Diagnostic route reconstructs the table from sens/spec/ppv/npv (`simple`, `optim` = BFGS on `.funconv2x2diag`, loss 10 if the denominator <= eps, `search` = 21^3 grid, first hit in column-major order) and finishes with `.largestremaindermethod`.
- `conv.delta`: derivative by `numDeriv::grad` (Richardson, eps 1e-4, d 1e-4, r 4, v 2), per row inside `try` (error -> NA); `ni` is also passed to `transf` when `transf` has a formal `ni`; arguments in `...` that partially match `func`/`method`/`side` raise R's error; final step is `escalc(GEN)` (see below).
- `conv.wald`: `ci.lb` given without `ci.ub` gives NA `vi`; `cifac` check warns "not halfway" for rows whose `vi` is missing; `level` is converted by `.level` (0.95 -> 95).
- `escalc(GEN)` finalisation: yi column attribute `measure` (GEN, or the existing column's measure for `conv.wald`), frame attributes `digits` (9 values named est..het), `yi.names`/`vi.names` (new name first, then the old ones, filtered to existing columns), class `c("escalc","data.frame")`, Inf recoded to NA with R's warning, NaN pairs and negative `vi` recoded to NA, `ni` column attribute kept; `append=FALSE` keeps the two columns and the frame attributes.
- `conv.fivenum`: attributes `tval`, `crit`, `sig`, `dist` on the mean column, plus `est` when the column pre-existed (`replace="complete"` drops `est`, as in R); studies with `n < 5` are excluded; `dist` is `pmatch`ed to norm/lnorm; any `lnorm` forces `luo/wan/shi` with a warning; `method` is prefix-matched by regex against the option lists (shi2020 is valid only for the SD method, luo2016 only for the mean). Unknown `...` arguments only warn.
- `replmiss`: factor `x` with an unseen level gives NA plus R's "invalid factor level, NA generated" warning; a Python `list` is an R list; `y` empty returns `x`.
- `dfround`: a matrix becomes a data frame with names "1","2",... when it has none; `drop0=FALSE` formats with `formatC`; non-numeric columns (logical, factor, character) are left alone; `digits` NA gives NA.

## Not ported (needs R packages)

(Historic: when this file was written, `conv.fivenum` methods `qe`, `bc`, `mln` (R package estmeansd) and `blue` (metaBLUE) raised `NotImplementedInPort`. They have been translated since 2026-12-01: `blue` is in the main package; `qe`, `bc` and `mln` are in the optional add-on `metafor-estmeansd` (`addons/estmeansd`, GPL-3.0-or-later). See `src/metafor/PROVENANCE.md`.)

## Numeric emulation notes

- `integrate` -> scipy `quad` (QUADPACK) with R's defaults (rel.tol = abs.tol = eps^0.25, limit 100); `ier != 0` or a non-finite value -> error -> NA as R's `try`. All `.int` and `walter2007` cases agree at rtol 1e-10.
- `optimize` = port of Brent_fmin, `uniroot` = port of R_zeroin2, `optim(method="BFGS")` = port of vmmin with R's numerical gradient (ndeps 1e-3).
- The reference R runs on arm64 and fuses `a + b*c`; Brent_fmin, R_zeroin2 and vmmin use `math.fma` at the sites clang would contract. This is what makes `transf.ztor.mode` (optimum at 0, value ~1e-16) agree with R at atol 0.

## Conventions and harness notes

- Python `float` = R double, `int` = R integer (only `drop0ifint` cares); `dict` = R list; `list` of mixed items = R list in `replmiss`; ndarray/list = unnamed vector; `NamedVector` = named atomic vector; `str` = name of a data column (R's non-standard evaluation; a literal string `dist="ln"` is passed as a 1-element array by the test).
- R's NA is a NaN with payload 1954 (`R_NA`); outputs do not distinguish NA from NaN, but `formatC`/`fmtx` print `NA` vs `NaN` correctly.
- Data frames are `RDataFrame` (ordered columns, `row_names`, frame `attrs`, `col_attrs`, `cls`); `conv.2x2` returns class `data.frame`, `conv.delta`/`conv.wald` return class `c("escalc","data.frame")`.
- Oracle input limitations handled by explicit hints in the test (not by the port): the oracle JSON drops the row names of `dfround-rownames` (taken from the expected output), drops the column attributes of the escalc input in the four `conv.delta-escalc-*` cases (rebuilt as `measure="OR"`, `ni = ai+bi+ci+di`), names the grid value `sep` while the call says `sep = sp`, stores JSON integers for R doubles, and cannot tell factors/lists from character/numeric vectors (ids `replmiss-factor-x`, `replmiss-list-x`, `replmiss-list-xy`, `dfround-factor-col`).
- Empty `fmtx`/`fmtp` results (R returns a zero-length list/logical with class noquote) are compared on length only.
