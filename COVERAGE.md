# Coverage: metafor for Python against R metafor 5.3-4

## Baseline and method

The comparison target is R metafor 5.3-4 (DESCRIPTION `Version: 5.3-4`, source commit `0031b3ea9d76a38fde69961af957a3fe16f40c1a`). The section structure of its reference index is read from the `_pkgdown.yml` of that commit (checksum recorded in `docs-port/shared/pkgdown-0031b3e.json`). The inventory is the parity ledger `parity/manifest.csv`, which holds one row for each of the 279 exported names of the pinned R namespace (`export` rows, including S3 methods and operators), plus rows for S3 methods, help topics and help-page arguments (1,849 rows in all).

These are coverage targets, not names re-exported by the Python package. The Python package is a translation with R's names (dots written as underscores) and R's argument names. A row labelled `works` means the function exists and was exercised against R; it does not mean every option matches. Per-function results, tolerances and open gaps are on the online site ([Compared with R](https://itchyshin.github.io/metafor-py/compared-with-r.html), Verification and Limitations pages) and in the `PROVENANCE-*.md` files of this folder.

## Status of the 279 exported names

| Python status in the ledger | Names | Meaning |
|---|---:|---|
| works | 148 | A Python function with the R name (dots as underscores) exists and was run against R. |
| works-different | 126 | An S3 method without its own Python name (for example `print.rma.uni`, `confint.rma.mv`, `forest.rma`); it is reached through the generic (`print`, `confint`, `forest`). |
| missing | 5 | The probe finds no Python function under R's own name: `[.list.rma`, `coef.permutest.rma.uni`, `coef.summary.rma`, `metafor.news`, `plot.vif.rma`. Four of them are reached under another name (`subset_list_rma`, `coef` for the two `coef` methods, `plot_vif`); only `metafor.news` has no Python counterpart. |

The package exports 296 names (`metafor.__all__`), which also include result types and data-frame helper classes that have no R export.

This table says whether a function exists under R's name. Two other counts say how well the functions agree with R, and they differ from this one and from each other because they count different things: the independent review of R's 279 names (268 done, 10 partial, 1 not applicable at the recount of 2 December 2026) and the site's labels for the 296 exported names (84 Measured, 67 Partly matches R, 69 Checked against R by a translation test, 76 NOT VERIFIED against R in the build of 4 December 2026). [COMPATIBILITY.md](COMPATIBILITY.md) explains the three counts.

## What is covered

- Models: `rma` and `rma_uni` (FE, random-effects and mixed-effects models, location-scale models through `scale=`), `rma_mv`, `rma_mh`, `rma_peto`, `rma_glmm` (its own engine, checked against `lme4`), `selmodel` and `matreg`.
- Effect sizes and data helpers: `escalc`, `vcalc`, `conv_*`, the `transf_*` family (58 functions), `to_long`, `to_table`, `to_wide`, `dfround` and the `fmt*` helpers.
- Inference and diagnostics: `predict`, `confint`, `anova`, `permutest`, `profile`, `robust`, `vif`, `blup`, `ranef`, `leave1out`, `cumul`, `influence` and related residuals and weights.
- Bias tests: `trimfill`, `fsn`, `regtest`, `ranktest`, `hettest`, `tes`.
- Plots (with matplotlib): `forest`, `funnel`, `baujat`, `radial`, `labbe`, `llplot`, `gosh`, `regplot`, `addpoly` and the `plot` methods.

## What is not covered, or covered only in part

The list that is kept up to date is the Limitations page of the site. In short:

- `metafor.news` (the other four names marked `missing` above are reached under another name).
- Options that raise a "not implemented" error rather than return a wrong answer; the Limitations page lists them (for `selmodel` three of R's optimisers are among them).
- Location-scale models, `rma_glmm`, `selmodel` and some plot and print outputs are recorded as partial: the site lists the cases that do not yet agree with R.
- Output of drawing functions is re-drawn with matplotlib and is not a pixel copy of R's graphics.
- On x86-64 Linux a small number of results differ more from R than on arm64 macOS; see [COMPATIBILITY.md](COMPATIBILITY.md).

The deliberate differences from R are in [COMPATIBILITY.md](COMPATIBILITY.md). Full parity is reached only when every public function and documented option of the pinned R release is implemented, checked against R and documented; a documented gap does not count as parity.
