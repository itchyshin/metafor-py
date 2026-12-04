# Findings for the package owners (lane diagram-tips-features)

R 5.3-4 is the reference. Nothing was changed in either worktree.

1. Julia forest plot: `forest(res, file=...)` warns "CairoMakie is not available" and returns the layout only, because CairoMakie is not in the project environment. The layout numbers (13 rows, x limits -4.85 and 4.12) match R and Python. The picture itself was not drawn in Julia. Call: `forest(rma(:yi, :vi, data=dat), file=f)`. R result: a PNG file and the same layout.
2. Names missing: `metafor.news` (R only). Python exports `points`, which Julia does not (Julia has `points_regplot`; in R `points` has one method, `points.regplot`).
3. Julia does not export `print` and `summary` as its own names; it extends `Base.summary` (8 methods) and prints through `show`. The parity table counts both as present and says why.
4. Julia functions such as `rma_uni`, `escalc` and `rma_mv` take `kwargs...`, so their argument names cannot be read from the method table. The cheat sheet assumes R name with dots as underscores; it was confirmed only for the arguments used in the tips (method, test, level, mods, subset, control, random, cluster, transf, data, slab-free calls) and for the explicit keyword lists of `forest`, `funnel`, `radial`, `regtest` and others.
5. Python `rma_uni` has no named parameters `ai`, `bi`, ..., `ni` that R's `rma.uni` lists; they are accepted through `**ddd` (checked: `rma_uni(measure="RR", ai="tpos", ...)` gives the same result as R). Python `regtest` has no named `subset`.
6. During the work the Python package once failed to import (`No module named 'metafor.w2_util'`) while modules were being renamed; it worked again a few minutes later. Not a defect, noted for timing.
7. No suspected R defects were found, so POSSIBLE-R-ISSUES.md was not touched.
