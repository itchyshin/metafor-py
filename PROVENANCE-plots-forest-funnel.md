# PROVENANCE: plots group C (forest.rma options, forest.default, funnel.rma / funnel.default), Python

Source: R metafor 5.3-4 (pinned 0031b3e): forest.rma.r, forest.default.r, funnel.rma.r, funnel.default.r,
misc.func.hidden.funnel.r (.funnel.legend), misc.func.hidden.r (.coladj).  Test: `tests/port/test_plots_forest_funnel.py` against
`planning/w3/oracle-w3-c.json` (59 cases; call behind each case: make-w3-c.R).  Rule: TRACE-SPEC (fn order,
compared argument keys, usr, return values); rtol 1e-10, REML-based cases 1e-8.  Traces: scratchpad `w3-out/py-<case>.json`.

## Result: 58 of 59 cases pass, 1 fails (forest.mods2), 0 skipped labels

| group | cases | max relative gap |
|---|---|---|
| forest.rma (DL, FE, REML no-fit, pred line/shade/bar/dist, weights, header, atransf/transf, order, rows, annotate, digits, alim/olim, col/shade/lty, ilab, mlab/efac/plim, mods, OR, mh, peto, top/rowadj/textpos) | 30 of 31 | 1.0e-10 (pred.shade colour ramp, REML 1e-8 rule), 2.1e-12 (pred.dist) |
| forest.default (plain, ci, sei, subset+ilab) | 4/4 | 1.9e-13 |
| funnel.rma (yaxis sei/vi/seinv/vinv/wi, REML, FE, mods, addtau2 3 levels, back/shade/hlines/refline, atransf, limits, label all/3, legend pvals/cis, rstandard/rstudent, OR sqrtni, mh, peto, rma.mv) | 24/24 | 4.2e-12 |
| funnel.default (plain, ni, sei two levels, subset) | 4/4 | 1.2e-14 |

The legend labels (R expressions) are rebuilt with a small model of R's deparse() line breaking and match R's text
exactly (0 skipped labels).

## Unmatched

- forest.mods2 (DL, ~ ablat + year): polygon x differs by 1.0e-10 absolute (relative 2.5e-5 at the worst near-zero
  value, rtol 1e-10 + atol 1e-12 rule). Cause: the design is ill conditioned (cond(X) = 5e5, year ~ 1950). R and the
  port differ in tau2 by 5.6e-11 relative and in QE by 5e-11. A 60-digit check gives exact QE = 28.325143657961595 and
  tau2 = 0.0790389578152543: the port (28.325143657829, 0.07903895781465) is the closer of the two (R: 28.325143656420,
  0.07903895781002). So R's own rounding error is the gap; matching it would need R's LINPACK QR path. Not fixed.
  Fit code belongs to rma_uni, untouched.

## Private constructions in the test (fit classes lack fields, owners not edited)

- rma_mv: R's rma.mv(yi, vi, random=~1|trial) stops at sigma2 = 0.31324353332939392 (nlminb, rel.tol 1e-10); the REML
  optimum is 0.31324325813648585 (= rma(method="REML") tau2, reached by the port to 1e-14). Compared directly, funnel.mv
  fails at 2.5e-8 (xlim). The test builds the port's rma_mv with R's sigma2 held fixed (then it matches), and sets
  `mv.measure = "RR"` (R takes the measure from attr(yi, "measure")).
- rma_uni(ai=..., measure="OR") stores no ni / ni_f; the test attaches n1 + n2 (funnel.OR.ni, yaxis sqrtni).
- rma_mh / rma_peto: slab and outdat_f attached as in PROVENANCE-plots-radial-labbe / B.
- forest.default / funnel.default take `measure=` for R's attr(yi, "measure"); R loses the attribute when `subset` is
  used in funnel.default (xlab "Observed Outcome"), the port mimics that.

## Not covered / known limits

- forest.rma: `order=` given as a vector is always treated as sort keys; R decides by deparsing the call text
  (`order(...)`). For the oracle case (a permutation) the port's result equals R's. predstyle 'shade'/'dist' with
  `transf` only for exp and tanh; `preddist=` takes a numeric vector and runs. rma.mv / rma.glmm / selmodel forests run
  (no oracle case here); forest of an rma.ls fit is refused with R's wording.
- funnel.rma: trimfill / selmodel / rma.ls objects, funnel.rma with moderators for rma.mv, and the legend for trimfill
  objects run now (no oracle case in this file).
- cex.adj (strheight of "O") is the approximation noted in PROVENANCE-plots-addpoly-gosh; no 13-study case reaches the threshold.
- Rendering (draw=True) was smoke-tested for forest.default, predstyle dist / shade, funnel legend, funnel of rma.mv, but
  the rendered figures were not inspected beyond saving without error.
