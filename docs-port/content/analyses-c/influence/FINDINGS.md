# Findings: analyses-c/influence (outliers and influential studies)

Page: `page-influence.md` (built from the three `results-influence-*.json` files). Data: `dat.normand1999` (k = 9, SMD, REML random-effects model). R metafor 5.3-4 (private library), Python `metafor-py-m2/src`, Julia `Metafor.jl-m2`.

## Files
- Scripts (write the JSON): `influence-r.R`, `influence-py.py`, `influence-jl.jl`; helpers `common.R/.py/.jl`.
- Display snippets (shown on the page, run alone, printed numbers checked): `influence.display-r.R`, `.display-py.py`, `.display-jl.jl`; checked by `check_display.py` into `CHECKED.md` (105 numbers per language, largest relative difference 4.7e-10; the snippets now also call `residuals`, `rstandard` and `weights`, so every table column comes from a call shown on the page).
- Figures: `influence-plot-r.png`, `influence-plot-py.png`, `influence-plot-jl.png` (the scripts write them).
- Page builder: `build_influence.py` with `build_lib.py`, `compare.py`; output `page-influence.md`.

## Regenerate
    export FIGENV=<folder holding a Julia environment with CairoMakie>   # needed for the Julia figure only
    ./run_all.sh                                    # R, Python, Julia, one at a time
    python3 build_influence.py
    FIGENV=... python3 check_display.py             # writes CHECKED.md

## Result
All saved numbers (residuals, hat values, leave-one-out, DFFITS, Cook's distance, covariance ratio, DFBETAS, flags, refit without study 3) agree with R to 4.2e-12 (Python and Julia). Study 3 is the only flagged study in all three languages. No suspected R defect; nothing added to POSSIBLE-R-ISSUES.md.

## What did not work or needs the owners' attention
1. No step was missing in Python or Julia. Calls used: `escalc`, `rma`, `residuals`, `rstandard`, `rstudent`, `hatvalues`, `weights`, `leave1out`, `influence`, `cooks_distance`, `dfbetas`, `plot_infl`.
2. Julia figure needs CairoMakie, which is not in the `Metafor.jl-m2` project environment. `using CairoMakie` failed there until an environment holding it was put on `JULIA_LOAD_PATH` (one was created in the scratch folder with offline `Pkg.add`). Also `render_trace` is not exported, so the script calls `Metafor.render_trace(pl.trace; file, size)`. `plot_infl(inf; draw=true, file=...)` also drew a figure but a very tall one (1800 x 2640 px).
3. Python `cooks_distance(res)` returns a plain array; R returns a named vector. Python `dfbetas(res)` returns a ListRma with a column named `intrcpt`; Julia returns a `PropDict` with the same column; R a data frame. Not numeric differences.
4. Python/Julia `influence` carry `is_infl` as a boolean/0-1 vector; R `is.infl` is logical. Converted to 0/1 for the comparison.
5. The run printed R's "unusually large" SMD warning for this data set (filtered from the log); Python and Julia print the same.
6. Only the intercept-only model was run, so DFBETAS has one column. A meta-regression (several DFBETAS columns) was not tested on this page. In R, `rma(yi, vi, mods = ~ ablat + year)` on `dat.bcg` flags study 4 (Cook's distance 7.3), a candidate for a second page or a note.
7. Python's check run needs the conda Python (numpy); the system `python3` has none (affects `compare.py`, `build_*.py`).
8. Not done: Baujat plot, `plot(cumul)`, `rma.mv` clusters (`cluster=` in the influence functions). Not run: DFBETAS for a meta-regression, `reestimate=FALSE`.

## Statistician check (fixed in build_influence.py, the snippets and check_display.py; page regenerated)
- Covariance ratio: study 4 is also below 1 (0.95; removing it lowers the standard error from 0.309 to 0.301). The page no longer says every other study is above 1.
- DFBETAS: the page now gives the actual shift (0.26, 0.83 full-fit standard errors) and says metafor divides by a standard error computed with the deleted-fit tau^2 (about 0.20), so DFBETAS -1.26 does not mean a shift larger than the standard error in the table.
- Provenance sentence now says the tables come from the full scripts; the snippets gained the `residuals`, `rstandard` and `weights` calls.
- "Next largest on every measure" narrowed to the four measures where it holds; the "one in twenty" remark replaced by the chance of at least one |z| > 1.96 among nine (37%).
- Count is now 273 numbers (two R^2 values that are NA in all three languages left out), with a note that some quantities are stored twice; the Julia figure's 3-column layout is mentioned.
- Not changed: absolute paths and folder names in this file, run_all.sh and check_display.py (local reproduction only; the page has none). The Julia figure still needs FIGENV.

## Final check fixes (2026-11-30)
- Cook's distance cut-off: the page said 0.46; the median of chi-squared with 1 df is 0.4549, so it now reads 0.45 (computed in `build_influence.py`, not typed).
- SMD warning: confirmed that R (`escalc`, metafor 5.3-4) and Python both print "One or more SMD values are unusually large (abs(yi) > 2)"; the only such value is study 3 (g = -2.32). One sentence after the snippets now names the warning and the study. Page regenerated; only those two sentences changed.
