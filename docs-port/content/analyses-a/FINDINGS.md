# Findings for the package owners (analyses-a)

All public calls used here ran and matched R 5.3-4 within 1e-6 (largest absolute difference over all saved numbers: 8.3e-10, latitude-and-year model). No suspected R defect; nothing appended to POSSIBLE-R-ISSUES.md.

Calls used: R `escalc`, `rma` (methods EE, DL, REML, ML, PM, SJ, HE, EB; tests z, knha, adhoc), `predict`, `confint`. Python and Julia: `load_dataset`, `escalc`, `rma`, `predict`, `confint`.

Interface differences (not numeric), for the owner to decide on:
1. Python `rma(..., mods=...)` takes arrays, not a formula or column names; coefficient names come back as `intrcpt`, `X1`, `X2` (R: `ablat`, `year`). Julia the same (matrix, intercept added automatically).
2. Python `predict(res, newmods=...)` was called with a 2-D array (n x p); Julia needs a matrix too. R takes a plain vector. A 1-D vector in Python was not tested.
3. Python `rma(...).weights` is `None` for method "EE" (not used by the pages; weights are computed from vi and tau2). Julia returns weights.
4. Python and Julia `escalc` print the same "unusually large" SMD warning as R for dat.normand1999 (one trial has |yi| above 2). Same behaviour.
5. One Python run, started while the machine was heavily loaded, did not finish in 2 minutes; a re-run took seconds. Not reproduced.
6. In R, `confint(res)` for tau^2 gives identical bounds for all seven estimators; Python and Julia match exactly.
