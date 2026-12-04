# metafor 5.3-4 private install (2026-11-28)

- Source: local pinned tree `scratchpad/pinned/x/metafor-0031b3ea9d76a38fde69961af957a3fe16f40c1a` (commit 0031b3e, DESCRIPTION Version 5.3-4, Date 2026-11-09). No network used.
- Command: `R CMD INSTALL --no-test-load -l /Users/z3437171/metafor-work/Rlib-5.3-4 <source dir>` -> `* DONE (metafor)`.
- Private library: `/Users/z3437171/metafor-work/Rlib-5.3-4` (contains only `metafor`).
- R: R version 4.6.0 (2026-04-24), platform aarch64-apple-darwin23 (macOS, Apple silicon).

## Verification

- With private lib first: `packageVersion("metafor")` = 5.3.4, loaded from `/Users/z3437171/metafor-work/Rlib-5.3-4/metafor`; a smoke `rma()` fit on simulated values ran (estimate 0.2351504).
- Without private lib: `packageVersion("metafor")` = 5.0.1, from `/Users/z3437171/Library/R/arm64/4.6/library/metafor` (unchanged).

## Dependencies (already installed in the user library; nothing downloaded)

| Package | Version |
|---|---|
| Matrix | 1.7.5 |
| metadat | 1.6.0 |
| numDeriv | 2016.8.1.1 |
| nlme | 3.1.169 |
| mathjaxr | 2.0.0 |
| pbapply | 1.7.4 |
| digest | 0.6.39 |

Base: methods, stats, utils, graphics, grDevices. Suggests packages were not checked or installed.

## Usage

```r
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
library(metafor)  # 5.3-4
```
