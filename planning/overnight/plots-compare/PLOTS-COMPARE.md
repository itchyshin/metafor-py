# Python vs R figures, by eye (2026-11-28)

R: metafor 5.3.4, R 4.6.0, PNGs from planning/w3/render-r.R (BCG trial data, same inputs as figpy.py; no data rows saved).
Python: figpy.py, matplotlib, package `metafor`. Each pair is in this folder as `<name>.png` (R left, Python right).
All 15 pairs were opened and looked at. Data, point positions, line positions, limits and tick values agree in every pair.
Python draws every point and line a little heavier than R (marker size, line width), and uses a larger font. Not listed per plot below.

| Plot | Matches | Differs |
|---|---|---|
| radial | points, band, regression line, y ticks (-2, 0, 2), x label | no x axis (R has 0 to 2); y label (z_i = y_i / sqrt(v_i + tau^2)) is drawn as a small stray fraction outside the plot, left of the arc; arc has no tick labels (R shows 0.45 to -1.62); no left axis bracket |
| labbe | diagonal, dashed estimate line, point positions, axis labels | bubble sizes spread wider in Python (largest about 2 times R's); R draws a full box and rotated y tick labels |
| baujat | point labels (study numbers), positions, grid | Python x axis runs to 1.75 with 0.25 steps (R 0.0 to 1.5 by 0.5); label text larger |
| llplot | all 13 curves, thickness and grey ramp by weight, vertical line at 0 | none visible beyond line weight |
| regplot | CI band, prediction band, line, points, axis ticks | bubbles larger in Python; regression line thicker |
| qqnorm | points, reference line, ticks | R shows the title "Normal Q-Q Plot", Python has none; R shows no top or right spine, Python matches |
| forest | row order, labels, estimates and CIs text, polygon, axis ticks (-3 to 2), header line | square sizes larger in Python; T12 CI line runs into its text label ("0.45 [-0.98, 1.88]"); x label sits on the bottom edge of the 640 px figure; R is shorter (700 x 500) |
| forest_pred | same as forest plus weights column (5.06% ...), log-scale ticks (0.05 to 7.39), dotted prediction interval | T12 CI line overlaps the weight text; ticks cramped (0.05 0.14 0.37 touch); x label on the bottom edge |
| funnel | triangle, pseudo-CI lines, y ticks (0 to 0.73), point positions | shading lighter grey in Python (R darker); points larger |
| funnel_tau2 | contour bands (3 shades), x range (-3 to 2), y ticks | band greys lighter in Python; points larger |
| plot_rma | 4 panels in R's order (forest, funnel, radial, standardized residuals), titles, data | radial panel has the radial problems above; forest panel has the T12 overlap and a detached x label |
| plot_infl | 8 panels in R's order (rstudent, dffits, cook.d, cov.r, tau2.del, QE.del, hat, weight), data, reference lines | no panel titles in Python (R prints the measure name above each); no "Study" label; cov.r y axis is log with labels "2 x 10^0", "6 x 10^-1" (R shows 1.0, 1.5, 2.0, 2.5 on a log scale); layout leaves an empty row at the top and rows too far apart |
| plot_gosh | histograms, density curves, scatter positions, axis ranges | R draws tiny dots, Python large grey circles; R has no left spine on histograms |
| forest_cumul | row order, "+ T2" labels, estimates, CIs, ticks (-2.5 to 0.5) | square sizes; T1 CI overlaps its text; x label on bottom edge |
| plot_cumul | path, grey ramp by order, tau^2 on y, grid, ticks | markers larger; Python y limits slightly tighter |

## Summary of real gaps (not just style)
1. radial: missing x axis, arc tick labels and a correctly placed z label (also hits plot_rma).
2. plot_infl: missing panel titles, log-axis label style, extra empty row.
3. qqnorm: missing title.
4. forest family: CI lines of the last rows run into the right-hand text; x label clipped at the bottom.
5. baujat: x tick spacing differs.
Python plot code was not changed in this pass (instructions: compare and report).

## llplot.OR (gap 3.3e-10) and llplot.OR.scale (1.9e-10) against rtol 1e-10
No change made, tolerance untouched. The ports compute Fisher's non-central hypergeometric mass exactly (normalising sum complete),
and agree with 40-digit mpmath values to 1e-15. R's `BiasedUrn::dFNCHypergeo` is the off value: it truncates the normalising sum at
precision 1e-10 and takes log-factorials of size about 1e6 by Stirling, so its answer carries 1e-10 level rounding noise (R minus exact is 1.5e-10 at lines.y[459]).
Matching R to 1e-10 would need BiasedUrn's exact floating-point operation sequence (source not available here, and downloading it was out of scope).
So the two cases stay as the two documented unmatched cases. Test counts before and after: unchanged, since no code was edited
(Python test_w3_a 47/2, test_w3_b 42/0, test_w3_c 59/1, run 2026-11-28 after the rename).

## Round 2 (2026-11-28, same day): fixes in src/metafor/w3_render.py
Re-rendered and looked at the pairs again after each fix.
1. radial: DONE. x axis (0 to 2 by 0.5, line only from first to last tick), arc tick labels (annotations were clipped by matplotlib's
   default `annotation_clip`), z label placed at R's margin line 7.1 with room on the left; same in the plot_rma radial panel.
   Default `axis()` calls now use R's pretty() ticks (GEPretty bias 0.8 / 1.7); ticks of several axis() calls on one side are merged.
2. plot_infl: DONE. Panel titles (bold) from `plot(main=)`, log axis labelled 1.0 1.5 2.0 2.5, rows tight (no empty band at the top).
3. qqnorm: DONE. Title "Normal Q-Q Plot" (R default when `main` is not given).
4. forest, forest_pred, forest_cumul: DONE for the stand-alone figures (wider canvas, 9.0 x 6.4 in; CI lines clear of the text, x label no longer clipped,
   x label placed at the `at` of R's mtext). NOT fully fixed: the forest panel inside plot_rma (2 x 2, narrow) still has the T12 CI touching its text.
5. baujat: DONE. Ticks are now pretty(): x 0.0, 0.5, 1.0, 1.5 as in R. Plot axes of other figures follow the same rule.
Julia was not touched in this round (its radial, multi-panel layout and stacked fractions were done earlier).

## Round 3 (2026-11-28): plot_rma forest panel (Python) and the Julia figures
Python: the forest panel inside plot_rma no longer has the T12 CI touching its text (text shrinks in 2 x 2 grids as in R, x label sits under the axis).
Julia (CairoMakie, pairs in `julia/`, R left, Julia right; src/port/w3_render.jl and plot_infl in w3_plot_rma.jl):
| Plot | Matches now | Still differs |
|---|---|---|
| radial | x axis (0 to 2 by 0.5), arc with tick labels, stacked z_i fraction, x label | R's x label ends in ", ..." too (it is in R's own label); fonts larger |
| baujat | point labels now 4, 8, ... (were 4.0, 8.0), pretty ticks | fonts larger |
| qqnorm | title "Normal Q-Q Plot", ticks -1.5 to 1.5 by 0.5 | fonts larger |
| plot_infl | panel titles, 4 x 2 grid (the fit now carries `mfrow`), cov.r log axis labelled 1.0 1.5 2.0 2.5 | 4 x 2 grid fills a taller canvas; fonts larger |
| forest, forest_pred, forest_cumul | CI lines clear of the text, log ticks 0.05 to 7.39, x label inside the canvas | fonts larger |
| funnel, funnel_tau2, regplot, llplot, labbe, plot_rma, plot_gosh, plot_cumul | default axes use R's pretty() ticks with common decimals | not re-inspected one by one after the last tick change |
Julia W3 suites after these edits (one process at a time, 2 threads): A 46 pass / 1 fail (llplot.OR), B 41 / 0, C 58 / 1 (forest.mods2). Same as before.

## Round 4 (2026-11-29): Julia plots by R's names, side by side with R 5.3-4
R: R 4.6.0 with metafor 5.3-4 (private library), PNG 700 x 600 (900 x 800 for the 2 x 2 figure). Julia: CairoMakie, called as a user would (`plot(res)`, `forest(res)` and so on).
BCG trial data, log risk ratios, REML. Each pair is in `julia-wave2/<name>.png` (R left, Julia right); all 22 pairs were opened and looked at.
Not drawn by R here: llplot with measure OR (R needs the BiasedUrn package, which is not installed; the pair uses measure GEN).

What changed in Julia
- `plot` is exported and draws by default for fits (rma.uni, rma.mh, rma.peto) and for the results of `cumul`, `influence`, `profile`, `permutest` and `gosh`. `plot(rma.mv)` and `plot(rma.glmm)` raise "Method not available", as R does.
- `forest` and `funnel` now take rma.mh and rma.peto fits, `cumul` results (forest), rma.mv fits (funnel), `trimfill` results (funnel, filled studies as open circles), vectors `forest(yi, vi)`, `funnel(yi, vi)` and `escalc` results. They draw by default.
- `forest(rma.uni)` and `funnel(rma.uni)` are drawn from R's recorded graphics calls, like every other class (they used a separate drawer before); `funnel` takes `legend`.
- `qqnorm(res)` works with R's default envelope. The envelope uses Julia's random numbers (give `seed` for a repeatable one) and its two lines are not smoothed (R smooths them with `supsmu`).
- Renderer: text sizes follow R (12 pt at cex 1, ticks and labels the same size), bold headers, the axis line from first to last tick on plots without a box (forest), dash patterns closer to R's, marker sizes closer to R's, whole-number ticks without ".0", several panels get a larger canvas, and the stray ", ..." at the end of the radial x label is no longer drawn. Widening of the plot region for graphics outside the box applies only to plots without a box.

| Plot | Matches | Still differs |
|---|---|---|
| forest | row order, labels, estimates and CIs text, polygon, axis bracket and ticks (-3 to 2), header line, bold header | squares a little smaller; text smaller relative to the canvas; the figure is taller and the rows are spaced more widely |
| forest_pred, forest_mh, forest_default | same as forest; weights column, log-scale ticks, fixed-effect polygon | with `forest(dat.yi, dat.vi)` the effect-size label is lost ("Observed Outcome", "Estimate [95% CI]") because a plain vector carries no measure; `forest(dat)` on the escalc result keeps it |
| forest_cumul | row labels ("+ T2"), estimates, CIs, ticks | none beyond forest; the figure in the folder uses the data order, R's the order of the effect sizes |
| funnel, funnel_tau2, funnel_mh, funnel_mods | triangle, shaded bands, y ticks (0 to 0.73), points, legend of the p-value bands | R's y tick labels are rotated and drop trailing zeros per label ("0.73"); Julia keeps them horizontal; R draws the left axis as a bracket |
| funnel_trimfill | triangle at the filled estimate, filled study as an open circle, ticks | none visible |
| radial | points, band, regression line, arc with tick labels, y ticks (-2, 0, 2), x axis 0 to 2, stacked z label | z label typeset in a different math font; y axis is longer in Julia |
| baujat | labels, positions, grid, pretty ticks | R draws a full box and heavier text |
| labbe | diagonal, dashed estimate line, point positions, limits | R draws a full box; bubble sizes slightly smaller |
| qqnorm | title, envelope, points, reference line, ticks | envelope lines are unsmoothed and drawn from different random numbers, so the band wiggles differently; R draws no top or right spine, Julia matches |
| regplot | CI band, line, points, ticks | the label of x comes from the matrix column name; none otherwise |
| llplot | all 13 curves, grey ramp, line at 0 | none beyond line weight |
| plot_rma (2 x 2) | four panels in R's order, titles, data | panels are less tight than R's; R shrinks text instead of growing the canvas |
| plot_infl (4 x 2) | eight panels in R's order, titles, data, reference lines, tick labels | R draws dashed reference lines heavier |
| plot_cumul | path, grey ramp, grid, ticks | the pair in the folder uses different study orders (Julia data order, R order of effect sizes), so the paths differ by construction |
| plot_gosh | histograms, density curves, scatter positions, ranges | histogram bars have grey edges in Julia (R white); the I^2 label is italic |

Left to do (not done in this round)
- `forest` for rma.mv, rma.glmm and selection models; `regplot` for rma.mv, rma.ls, rma.glmm and selection models; `radial` and `labbe` for rma.glmm; `funnel` for rma.glmm and rma.ls. These still raise a method error.
- `plot_vif` needs `vif(sim = TRUE)`, which Julia does not have, so `plot(vif(...))` has no input.
- `supsmu` smoothing of the qqnorm envelope.
- R rotates y tick labels on funnel plots and drops trailing zeros per label; Julia does neither.
