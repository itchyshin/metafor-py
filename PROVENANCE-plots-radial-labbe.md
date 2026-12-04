# PROVENANCE: plots group A (radial, labbe, baujat, llplot, qqnorm, regplot), Python

Source: R metafor 5.3-4 (pinned commit 0031b3e): radial.rma.r, labbe.rma.r, baujat.rma.r, llplot.r (with `.dnchgi()`
and `.trapezoid()`), qqnorm.rma.{uni,mh,peto}.r, regplot.rma.r, plus `.setlab()`, `.coladj()`, `fmtx()`, `axTicks()`
(R graphics engine `GEPretty`) as needed.  Copyright Wolfgang Viechtbauer, GPL-2.0-or-later; every file keeps the SPDX
header.  Authority: real R output in `planning/w3/oracle-w3-a.json` (built by make-w3-a.R).

Architecture: `plot_trace.Trace` records R's primitives (plot, points, lines, ...) with R's argument names in R's order;
`plot_render.render` replays a trace on matplotlib; each port returns a `PlotData` with R's return value plus `trace`,
`fig`, `ax`, `usr`.

## Unmatched at rtol 1e-10 (a finding, not hidden)

| case | measured max relative gap | cause |
|---|---|---|
| llplot.OR | 3.3e-10 (individual curve values 1.5e-10 to 3.3e-10; plot ylim/usr 1.0e-10) | BiasedUrn floating-point noise |
| llplot.OR.scale (scale=FALSE, xvals=100) | 1.9e-10 | same |

`BiasedUrn::dFNCHypergeo` evaluates log-factorials of size ~1e6 for trials with ~88 000 per arm (BCG trial 8: counts
505/87886 vs 499/87892) and so carries a cancellation error of about 1 ulp of 1e6 (1e-10 relative).  The port computes
the same probability by the stable ratio recurrence and agrees with a 40-digit mpmath evaluation to 1e-15
(0.024813349779276263 against port 0.0248133497792757), whereas R returns 0.0248133497839171 (1.9e-10 off).  Matching R
to 1e-10 would need BiasedUrn's exact floating-point operation sequence (its C++ source is not available here; five
plausible orderings of Stirling `LnFac` terms were tried and none came closer to R than 3e-10 on trial 8).  Per-study R-versus-exact differences of BiasedUrn grow with the support size (about 1e-13 for trials with n<20,
5e-11 for n=310, 2e-10 for n=1004).  The other 5 llplot cases (GEN x2, three R-error
cases) pass.

## Not ported
- `qqnorm(envelope=TRUE)`: raises `NotImplementedInPort` (needs R's RNG, 1000 draws, and supsmu()).  `qqnorm(type="rstudent")`
  for rma.mh / rma.peto raises too (rstudent of those classes is outside this group).
- `regplot(pred=<predict() object>)`: raises `NotImplementedInPort`; `pred=True/False` only.
- `labbe(ci=/pi=)` for rma.mh / rma.peto objects (R has no predict() for them either): raises.
- Class gates: radial / labbe / baujat / qqnorm accept the classes R accepts (rma.uni, rma.mh, rma.peto where R does),
  others raise; rma.glmm, selmodel, location-scale objects are not supported.

## Objects (what the port's fits lack, owned by another group)
- `rma_mh()` / `rma_peto()` ignore `slab=` and `rma()` / `rma_mh()` / `rma_peto()` do not store `outdat_f` (R's
  `x$outdat.f`, the arm-level counts).  labbe() needs `x.outdat_f`; baujat() needs it for mh/peto refits; radial /
  baujat / qqnorm use `x.slab` (falling back to the ids).  The test attaches both attributes
  (`fit.outdat_f = dict(ai=, bi=, ci=, di=)`, `fit.slab = ...`).  Recommended fix in rma_uni/rma_mh_peto: store them.
- baujat() refits with `rma_uni(..., subset=<bool mask>)`, `rma_mh/rma_peto(..., subset=<bool mask>)` (R: `subset=-i`).

## Quirks reproduced from R
- labbe: the `psize[not.na]` line in R is a no-op when `psize` is NULL; with a user `psize` and NA arms R does not subset it.
- labbe: `x$ids[not.na]` in the return value uses the arm-level `not.na` computed inside labbe, as R does.
- regplot: the legend is drawn twice (an invisible text-only legend, then the symbols), as R does.
- llplot: `lwd` / `col` are indexed by `rank(vi)`; tied (non-integer) ranks are truncated like R's indexing.

## Gaps in the renderer (round 1)
`plot_render` replays plot, polygon, lines, segments, points, text, abline, axis, mtext, box, grid, rect, arrows, rug,
title, legend, qqnorm.  Not yet: layout, hist, density, contour, image, curve, symbols, lowess (needed by later groups);
R `expression()` labels are converted to mathtext on a best-effort basis (plain text if the conversion fails).  The figure
is a faithful re-drawing, not a pixel copy; only the trace is compared with R.
