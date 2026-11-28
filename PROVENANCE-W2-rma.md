# PROVENANCE-W2-rma (rma.uni gaps), R metafor 5.3-4 (pinned 0031b3ea)

Ported from `rma.uni.r`: formula engine (`w2_formula.py`: `+ - 0 1 * : I() poly() log() exp() sqrt() factor() scale()`,
treatment coding, R term labels), numeric subset, logical `btt`, `vi` scalar recycling, slab NA and duplicate naming,
measure validation, `add`/`to` vectors, `vtype` pass-through to escalc, `i2def`/`r2def` checks, location-scale models
with fixed `alpha` (NA = estimate, number = fixed; Hessian only over the free components; `parms` counts free alpha).

## R quirks reproduced (the port raises or behaves the same)
- Logical `btt` is rounded to 0/1 and then used as numeric positions (`c(F,T,T,F)` gives `btt=1`).
- `i2def` other than "1"/"2" raises "object 'vt' not found".
- `slab` with NA raises "NAs in study labels."; duplicates are made unique (`a.1`, `a.2`).
- `add`/`to` vectors: only the first element is used.
- `max(0, NaN)` is NaN; sums use sequential accumulation.

## Measured gaps (override table `_GAP_IDS` in tests/port/test_w2_rma.py)
- 27 location-scale cases (ls-*): R optimises with nlminb (PORT); the port reaches the exact optimum (gradient < 1e-13).
  R's own answer is only converged to about 1e-8 to 1e-5, and its Hessian is taken at that point. Measured maximum
  relative gaps: beta 1.2e-5 (ls-btt), se 1.5e-6, se.alpha 6.7e-4 (ls-btt, ls-scale-only), p-values 2.5e-5.
  Tolerance used for these ids only: rtol 2e-3, atol 1e-8 (p-values relative only).
- mods-ablat-x-year: QEp relative gap 1.05e-8 (limit 1e-8); same override mechanism.
- ls-alpha-fixed: p-value gap 1.1e-8.

## Not matched (8 failures)
- GENQM x3 (m-GENQM, m-mods-GENQM, m-mods2-GENQM): needs CompQuadForm::farebrother; not ported (NotImplementedInPort).
- ls-link-identity, ls-optbeta, ls-randhet: not ported (identity link needs constrOptim; optbeta/randhet need the joint
  beta/alpha/omega2 optimisation).
- ls-norm: flat likelihood. alpha[2] port -34.9 vs R -24.2 (rel 0.445), I2 1.5e-12 vs 6.9e-8. R stops early on a flat
  ridge; no tolerance can cover it, so it stays a documented failure.
- mods-matrix: R errors because `mods` is a named list; the port accepts a dict of columns as a convenience, because
  `test_w4_bias` (another lane) passes mods that way. Deliberate difference.

## Harness changes (representation only, no numerics): tests/port/w2_common.py, test_w2_rma.py
- Numeric `subset` from the spec is converted to a mask with 1-based R semantics.
- String-valued expected entries compare as strings; `measure` is not compared when the spec gives no ai (the harness has
  no vector attributes, R reads attr(yi, "measure")).
