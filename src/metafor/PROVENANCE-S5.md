# Provenance, slice S5 (print / summary text output)

Source: R package `metafor` 5.3-4, pinned commit `0031b3e` (GPL-2.0-or-later, Wolfgang Viechtbauer). This slice is
distributed under the same licence. Output is plain text (no ANSI colour, i.e. `mstyle` is the identity).

| Python | R origin | Status |
|---|---|---|
| `_print.render_rma_uni` (`RmaUni.print/format/__str__/__repr__`) | `R/print.rma.uni.r` (rma.uni branch only) | structure-copied; rma.ls, selmodel, rma.gen, robust, trimfill branches NOT ported (`NotImplementedInPort`; `repr()` of such models falls back to the old short form) |
| `RmaUni.summary()` -> `SummaryRma` | `R/summary.rma.r`, `R/print.summary.rma.r` | adapted: wrapper whose print uses `showfit=TRUE` |
| `_print.render_escalc`, `Escalc.head` | `R/print.escalc.r`, `head()` | adapted: yi/vi columns via `fmtx`, other columns formatted like `format()`; no `digits` attribute is stored on `Escalc` (default 4) |
| `_print.render_list_rma` (predict, leave1out) | `R/print.list.rma.r` | adapted; `X` matrix columns formatted with a 7-significant-digit `format()` imitation (UNVERIFIED, not in oracle) |
| `_print.render_confint` | `R/print.confint.rma.r` | structure-copied |
| `_print.render_anova` (types `Wald.btt`, `LRT`) | `R/print.anova.rma.r` | structure-copied; `Wald.Xb`, `Wald.att`, `Wald.Za` NOT ported |
| `fmtx`, `fmtp`, `fmtt`, `format_btt`, `get_digits`, `vector_lines`, `df_lines`, `table_text` | `R/formatters.r`, `.format.btt`, `.get.digits`, `.print.vector`, `.print.table` in `R/misc.func.hidden.r` | structure-copied |

## Deviations / notes
- `symnum()` stars: an NA p-value gets an empty symbol (R: `na=FALSE`); not covered by the oracle.
- The stars column is left-justified (as R's `symnum` object prints inside a data frame); verified on the oracle (`rma_mods_print`).
- Matrix wrapping at width 80 re-implements R's `print.matrix` column chunking (verified by the oracle for `escalc_print`, `escalc_head`, `leave1out_print`).
- `predict()` now labels a single predicted value with `""` (R: `if (k.new == 1L && is.null(rnames)) slab <- ""`); previously `1`.
- `leave1out()` now returns its columns in R's order (`estimate, se, zval|tval, pval, ...`); results carry `digits`.
- `ListRma.__str__`: not a general R `format`; dispatches on content (anova / confint / list.rma).
- Beyond the oracle, `digits=2`, `test="knha"` (columns `tval`, `df`) and `anova(type="LRT")` render without error and follow the R code, but are UNVERIFIED against real R.

## Module renames (S1-S7 housekeeping)
`forest.py`, `funnel.py`, `permutest.py`, `selmodel.py` -> `_forest.py`, `_funnel.py`, `_permutest.py`, `_selmodel.py`, so
`metafor_port.forest` etc. are the functions (previously shadowed by the same-named submodules).
`import metafor_port.forest` therefore no longer exists as a module import; use `from metafor_port import forest`.

## Unresolved gaps
None against the oracle: all 11 exact-text cases in `tests/port/test_s5_bcg.py` match R character for character.
