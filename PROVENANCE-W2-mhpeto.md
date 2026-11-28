# PROVENANCE-W2-mhpeto, R metafor 5.3-4 (pinned 0031b3ea)

`rma_mh_peto.py` rewritten from rma.mh.r and rma.peto.r: all measures (OR, RR, RD, IRR, IRD), slab, k.pos, numeric
subsets, scalar/vector `add` and `to`, `drop00` variants, `outdat`/`outdat_f`, CMH/Tarone/IRR tests, error cases.
`RmaMh`/`RmaPeto` get `format`, `print`, `summary` (via `w2_print`). `RmaPeto` subclasses `RmaMh`; neither is a
subclass of `RmaUni`.

Result: 137/137 oracle cases match at the default tolerance (rtol 1e-8, atol 1e-10). No overrides. Not covered: nothing
known; the oracle has no GLMM-style or exact-conditional (Mantel-Haenszel exact) cases.
