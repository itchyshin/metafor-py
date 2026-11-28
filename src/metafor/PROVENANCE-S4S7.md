# Provenance (slices S4 and S7: plots, permutest, selmodel)

Source: R package `metafor` 5.3-4, pinned commit `0031b3e` (GPL-2.0-or-later, Wolfgang Viechtbauer).
This port is distributed under the same licence. Legend as in `PROVENANCE.md`.

| Python | R origin | Status |
|---|---|---|
| `funnel.funnel` (argument checks, ylim/xlim rules, 10 percent expansion, CI-region construction, label rules, returned `x`,`y`,`slab`) | `funnel.rma()` in `funnel.rma.r` | structure-copied; drawing re-done in matplotlib |
| `forest.forest` (row/NA/order logic, CI bounds, `alim`/`at`/`xlim`/`ylim` rules, area split, `psize`, annotation strings, returned list) | `forest.rma()` in `forest.rma.r` | structure-copied; drawing re-done in matplotlib |
| `_plot_utils.r_pretty` | R `pretty.default()` / `R_pretty()` (R-core `src/appl/pretty.c`) | ported from R-core C source |
| `_plot_utils.coladj_light`, `fmtx`, `setlab` | `.coladj()`, `fmtx()`, `.setlab()` | adapted (light theme only; `setlab` covers RR/OR/IRR/RD/MD/SMD/COR, other measures get the generic label) |
| `permutest.permutest` (exact enumeration, p-value definitions, `QMp`, `permci`, `exact="i"`) | `permutest.rma.uni()` in `permutest.rma.uni.r`, `.permci()` | structure-copied |
| `permutest._unique_perm_labels` | `.genuperms()` (misc.func.hidden.permutest.r) | adapted (same set of distinct permutations, different order) |
| `selmodel.selmodel`, `_typedef`, `_wi_factory`, `_ll_cont/_ll_stepfun/_ll_trunc`, `_unpack`, `_mapfun`, `_mapinvfun`, `_ptable` | `selmodel.rma.uni()` and `.selmodel.*` in `misc.func.hidden.selmodel.r` | structure-copied (integrals: `scipy.integrate.quad` = the same QUADPACK `qagi` as R `integrate()`, same `rel.tol`/`abs.tol`/`subdivisions`) |
| `selmodel.optim_bfgs` | R `optim(method="BFGS")` (`vmmin` + finite-difference `fmingr`, R-core `src/appl/optim.c`, `src/main/optim.c`) | ported from R-core C source |
| Hessian | `numDeriv::hessian(method.args=list(r=6))` | reuses `_optim.numderiv_hessian` (S2) |

## Differences from R (all deliberate, all documented)

* **Plots return data, draw with matplotlib.** The numeric lists returned by `forest()`/`funnel()` follow R
  (rtol 1e-8 against the oracle). The picture is a re-drawing: R's device is emulated only through a 7 x 7 inch
  figure with R's margins; fonts differ (annotation column is monospace and 0.78 x the label size so that the
  columns line up in matplotlib's proportional fonts). `cex` is decided with an approximation of
  `strheight("O")` (0.72 x 12 pt on R's 5.36 inch tall plot region), the one place where the returned
  list depends on the font metrics; it equals R's value (1) for the BCG cases.
* Plots not ported: `predstyle="shade"/"dist"`, `rma.mv`/`rma.ls` objects, trim-and-fill objects, `fonts`,
  `tabfig`, `forest.default`, `forest.cumul`, `legend` in `funnel()` (accepted, ignored).
* **`order=` vector in `forest()`** is always taken as sort keys (R guesses between keys and an existing
  `order()` result by inspecting the call; Python cannot).
* **permutest, random version.** R's `set.seed()` + `sample()` / Mersenne-Twister stream is not reproduced
  (numpy's generators differ). `rng=` takes a `numpy.random.Generator` or an integer seed; results are only equal
  to R's up to Monte Carlo error. The exact version (what the oracle covers) is identical to R.
  The first random draw is always the observed data, as in R.
* **permutest, `extendInt`** for `permci` is limited to `"no"` (S2 `uniroot` limitation). Progress bar not ported.
* **selmodel optimiser.** R's `optim(method="BFGS")` is ported (`vmmin`, `ndeps=1e-3`, `reltol=sqrt(eps)`,
  `maxit=100`), so iterates and the convergence failure of `type="stepfun"` on BCG follow R. Other optimisers
  (`nlminb`, `nloptr`, ...), `type="stepcon"` (needs Rsolnp/nloptr) and `hesspack` other than numDeriv raise
  `NotImplementedError`. Control entries that selmodel does not own are passed to the ported `optim`
  (`maxit`, `reltol`, `abstol`, `ndeps` only).
* `beta` etc. are 1-d arrays and `vb` a p x p array (S2 convention); `RmaUniSelmodel` subclasses `RmaUni`.
* Not ported in selmodel: `plot()`/`profile()`/`confint()` methods for the result, `verbose` plots.

## Measured gaps against the oracle (BCG, k = 13, ML)

| quantity | worst relative difference | asserted |
|---|---|---|
| funnel `x`,`y` (sei, vi, seinv) | 5e-14 | rtol 1e-8 |
| forest `xlim`,`alim`,`at`,`ylim`,`rows`,`textpos`,`areas` | exact | rtol 1e-8 |
| permutest exact (k = 8: intercept-only and meta-regression) | exact (identical p-values, 1e-15 on zval/CI) | rtol 1e-8 |
| selmodel log-likelihood AT R's parameters (5 types) | 4e-14 absolute | 1e-8 |
| selmodel estimates beta, tau2, delta, ll, LRT, LRTp (5 types) | 1e-9 (beta/halfnorm/power), 3e-7 (negexp, logistic delta) | rtol 1e-5 |
| selmodel `se`, `se.delta` | 4e-6 (negexp `se`), 8e-6 (logistic `se.delta`); <= 3e-9 for beta/halfnorm/power | rtol 1e-5 |

The negexp/logistic cases have delta at ~0.02-0.04 close to the lower bound where the likelihood is very flat; their
Hessian (finite differences with step 0.1*|x|) is the most sensitive quantity, hence the larger gaps. `stepfun`
did not converge in R; the port raises `RuntimeError("Optimizer (optim) did not achieve convergence (convergence = 1).")`,
the same message. With `control=dict(maxit=2000)` it converges, but delta_2 runs to its upper bound (100) because the
interval (0, 0.025] contains no observed p-value: a data property, not a port issue.
