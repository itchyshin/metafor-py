# Plots

```{raw} html
<h2 id="start-here">Start here</h2>
<p>23 plot pages in four groups, and further plot pages are listed at the foot of this page. Each page shows the Python figure, the script that draws it and how to read it, with a link to a page that sets it beside the R figure. Thumbnails show the Python figure. One page (forest plot that keeps trials with missing data) can show the R figure only, and says why.</p>
<h2 id="standard-plots">Standard plots</h2>
<p>Drawn from the same 13 BCG vaccine trials and the same random-effects model.</p>
<div class="plotgrid"><a class="plotcard" href="plots/forest.html"><img src="_static/plots/thumb/forest-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot (Python version)"><strong>Forest plot</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/funnel.html"><img src="_static/plots/thumb/funnel-py.png" width="420" loading="lazy" alt="Thumbnail of the funnel plot (Python version)"><strong>Funnel plot</strong><span><code>funnel</code> (R: <code>funnel.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/radial.html"><img src="_static/plots/thumb/radial-py.png" width="420" loading="lazy" alt="Thumbnail of the radial (Galbraith) plot (Python version)"><strong>Radial (Galbraith) plot</strong><span><code>radial</code> (R: <code>radial.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/labbe.html"><img src="_static/plots/thumb/labbe-py.png" width="420" loading="lazy" alt="Thumbnail of the l&#x27;Abbe plot (Python version)"><strong>L&#x27;Abbe plot</strong><span><code>labbe</code> (R: <code>labbe.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/baujat.html"><img src="_static/plots/thumb/baujat-py.png" width="420" loading="lazy" alt="Thumbnail of the baujat plot (Python version)"><strong>Baujat plot</strong><span><code>baujat</code> (R: <code>baujat.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/qqnorm.html"><img src="_static/plots/thumb/qqnorm-py.png" width="420" loading="lazy" alt="Thumbnail of the normal quantile plot (Python version)"><strong>Normal quantile plot</strong><span><code>qqnorm</code> (R: <code>qqnorm.rma.uni</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/regplot.html"><img src="_static/plots/thumb/regplot-py.png" width="420" loading="lazy" alt="Thumbnail of the bubble plot of a meta-regression (Python version)"><strong>Bubble plot of a meta-regression</strong><span><code>regplot</code> (R: <code>regplot.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/cumul.html"><img src="_static/plots/thumb/cumul-forest-py.png" width="420" loading="lazy" alt="Thumbnail of the cumulative meta-analysis plots (Python version)"><strong>Cumulative meta-analysis plots</strong><span><code>cumul</code> (R: <code>cumul.rma.uni</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/influence.html"><img src="_static/plots/thumb/influence-py.png" width="420" loading="lazy" alt="Thumbnail of the influence diagnostics (Python version)"><strong>Influence diagnostics</strong><span><code>plot_infl</code> (R: <code>plot.infl.rma.uni</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/profile.html"><img src="_static/plots/thumb/profile-py.png" width="420" loading="lazy" alt="Thumbnail of the profile likelihood plot (Python version)"><strong>Profile likelihood plot</strong><span><code>plot_profile</code> (R: <code>profile.rma.uni</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/gosh.html"><img src="_static/plots/thumb/gosh-py.png" width="420" loading="lazy" alt="Thumbnail of the gOSH plot (Python version)"><strong>GOSH plot</strong><span><code>plot_gosh</code> (R: <code>plot.gosh.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/plotrma.html"><img src="_static/plots/thumb/plotrma-py.png" width="420" loading="lazy" alt="Thumbnail of the default four-panel plot (Python version)"><strong>Default four-panel plot</strong><span><code>plot_rma</code> (R: <code>plot.rma.uni</code>)</span><span class="small">Checked against R by eye</span></a></div>
<h2 id="forest-plot-variations">Forest plot variations</h2>
<p>Extra columns, subgroups, several interval levels, moved text, superscripts and many estimates per study.</p>
<div class="plotgrid"><a class="plotcard" href="plots/forest-het.html"><img src="_static/plots/thumb/forest-het-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with count columns and heterogeneity (Python version)"><strong>Forest plot with count columns and heterogeneity</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/forest-subgroups.html"><img src="_static/plots/thumb/forest-subgroups-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with subgroups (Python version)"><strong>Forest plot with subgroups</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/forest-multici.html"><img src="_static/plots/thumb/forest-multici-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with two interval levels (Python version)"><strong>Forest plot with two interval levels</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/forest-textpos.html"><img src="_static/plots/thumb/forest-textpos-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with the annotation column moved (Python version)"><strong>Forest plot with the annotation column moved</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/forest-superscript.html"><img src="_static/plots/thumb/forest-superscript-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with superscript reference numbers (Python version)"><strong>Forest plot with superscript reference numbers</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/forest-grouped.html"><img src="_static/plots/thumb/forest-grouped-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot of many estimates per study (Python version)"><strong>Forest plot of many estimates per study</strong><span><code>forest</code> (R: <code>forest.default</code>)</span><span class="small">Checked against R by eye</span></a></div>
<h2 id="orchard-and-caterpillar-plots">Orchard and caterpillar plots</h2>
<p>Many estimates at once: dots by group, or all estimates sorted by size.</p>
<div class="plotgrid"><a class="plotcard" href="plots/orchard.html"><img src="_static/plots/thumb/orchard-py.png" width="420" loading="lazy" alt="Thumbnail of the orchard-style forest plot of BCG trials by allocation method (Python version)"><strong>Orchard-style forest plot of BCG trials by allocation method</strong><span><code>forest</code> (R: <code>forest.default</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/caterpillar.html"><img src="_static/plots/thumb/caterpillar-py.png" width="420" loading="lazy" alt="Thumbnail of the caterpillar plot of 100 effect sizes (Python version)"><strong>Caterpillar plot of 100 effect sizes</strong><span><code>forest</code> (R: <code>forest.default</code>)</span><span class="small">Checked against R by eye</span></a></div>
<h2 id="data-handling">Data handling</h2>
<p>Exact intervals, aggregated estimates and missing data.</p>
<div class="plotgrid"><a class="plotcard" href="plots/exact-ci.html"><img src="_static/plots/thumb/exact-ci-py.png" width="420" loading="lazy" alt="Thumbnail of the wald and exact confidence intervals for the BCG odds ratios (Python version)"><strong>Wald and exact confidence intervals for the BCG odds ratios</strong><span><code>forest</code> (R: <code>forest.default</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/aggregated.html"><img src="_static/plots/thumb/aggregated-py.png" width="420" loading="lazy" alt="Thumbnail of the forest plot with one aggregated estimate per study (Python version)"><strong>Forest plot with one aggregated estimate per study</strong><span><code>aggregate</code> (R: <code>aggregate.escalc</code>)</span><span class="small">Checked against R by eye</span></a>
<a class="plotcard" href="plots/missing.html"><img src="_static/plots/thumb/missing-r.png" width="420" loading="lazy" alt="Thumbnail of the forest plot that keeps trials with missing data (R version)"><strong>Forest plot that keeps trials with missing data</strong><span><code>forest</code> (R: <code>forest.rma</code>)</span><span class="small">Checked against R by eye</span></a></div>
```

## Status of each plot function

```{raw} html
<p>Two separate questions apply to every plot function. (1) Does the recorded graphics-call trace match R's? The plot test report records this, but no tolerance is recorded for the plot groups (each row on the <a href="verification.html">Verification</a> page shows <em>Tolerance: none recorded</em>), so do not assume 1e-10; the measured gaps for plot groups are listed on the Verification page. These are matches of recorded trace data, not of figures. (2) Does the function draw a figure here? That depends on the renderer. The 24 figures in the gallery above were drawn by the scripts on each plot page, 23 of them in Python and R and one in R only, and the figures were looked at side by side. Rendering is a re-draw and not a pixel copy of R. The differences found are listed on each plot page. The smoke calls below used <code>draw=False</code>, which returns the plot data without drawing; <code>draw=True</code> was not called by this table.</p>
<p>Known drawing differences from R are listed on the plot pages: the profile plot has no connecting line, the default four-panel plot has a label overlap in its forest panel, and the radial plot has more empty space than R's. The gallery figures were looked at, not tested.</p>
<table class="ref"><thead><tr><th>Function</th><th>Status</th><th>R counterpart</th><th>Trace comparison with R (plot test report)</th><th>Smoke call in this build</th></tr></thead><tbody>
<tr data-name="forest"><td><a href="reference/forest.html"><code>forest</code></a></td><td><span class="badge ok" title="Measured, 1 case set aside">Measured, 1 case set aside</span></td><td>forest, forest.cumul.rma, forest.default <span class="small">(done by <code>forest</code> when it is given a vector of estimates; the group record has no separate forest.default comparison; see <a href="compared-with-r.html#c-forest-default">Compared with R</a>)</span>, forest.rma</td><td><a href="verification.html#plots_forest">52 of the 53 R cases matched, 1 did not; 11 of the 53 are R errors, which Python also raised with the same text in 11</a> (R cases: 53)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="funnel"><td><a href="reference/funnel.html"><code>funnel</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>funnel, funnel.default, funnel.rma</td><td><a href="verification.html#plots_funnel">45 of the 45 R cases matched, 0 did not; 8 of the 45 are R errors, which Python also raised with the same text in 8</a> (R cases: 45)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="radial"><td><a href="reference/radial.html"><code>radial</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>radial, radial.rma</td><td><a href="verification.html#plots_radial">17 of the 17 R cases matched, 0 did not; 3 of the 17 are R errors, which Python also raised with the same text in 3</a> (R cases: 17)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="labbe"><td><a href="reference/labbe.html"><code>labbe</code></a></td><td><span class="badge ok" title="Measured, 2 cases set aside">Measured, 2 cases set aside</span></td><td>labbe, labbe.rma</td><td><a href="verification.html#plots_labbe">17 of the 18 R cases matched, 1 did not; 3 of the 18 are R errors, which Python also raised with the same text in 3</a> (R cases: 18)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="baujat"><td><a href="reference/baujat.html"><code>baujat</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>baujat, baujat.rma</td><td><a href="verification.html#plots_baujat">15 of the 15 R cases matched, 0 did not; 1 of the 15 are R errors, which Python also raised with the same text in 1</a> (R cases: 15)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="llplot"><td><a href="reference/llplot.html"><code>llplot</code></a></td><td><span class="badge ok" title="Measured, 17 cases set aside">Measured, 17 cases set aside</span></td><td>llplot</td><td><a href="verification.html#plotdat_llplot">36 of the 53 compared R cases matched, 17 did not; 14 of the 53 are R errors, which Python also raised with the same text in 12; first comparison 35 of 53</a> (R cases: 53)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="qqnorm"><td><a href="reference/qqnorm.html"><code>qqnorm</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>qqnorm.rma.glmm, qqnorm.rma.mh, qqnorm.rma.mv, qqnorm.rma.peto, qqnorm.rma.uni</td><td><a href="verification.html#plots_qqnorm">30 of the 30 R cases matched, 0 did not; 3 of the 30 are R errors, which Python also raised with the same text in 3</a> (R cases: 30)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="regplot"><td><a href="reference/regplot.html"><code>regplot</code></a></td><td><span class="badge ok" title="Measured, 2 cases set aside">Measured, 2 cases set aside</span></td><td>regplot, regplot.rma</td><td><a href="verification.html#plots_regplot">25 of the 27 R cases matched, 2 did not; 3 of the 27 are R errors, which Python also raised with the same text in 3</a> (R cases: 27)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="addpoly"><td><a href="reference/addpoly.html"><code>addpoly</code></a></td><td><span class="badge partly" title="Partly matches R">Partly matches R</span></td><td>addpoly, addpoly.default, addpoly.predict.rma, addpoly.rma</td><td><a href="verification.html#plotdat_addpoly">210 of the 212 compared R cases matched, 2 did not; 21 of the 212 are R errors, which Python also raised with the same text in 20; first comparison 186 of 212; 1 regression (matched in the rerun of 15 December, not matched now)</a> (R cases: 212)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="plot_rma"><td><a href="reference/plot_rma.html"><code>plot_rma</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>plot.rma</td><td><a href="verification.html#plots_plotrma">9 of the 9 R cases matched, 0 did not; 1 of the 9 are R errors, which Python also raised with the same text in 1</a> (R cases: 9)</td><td>Called with one rma_uni fit and draw=False: returned a dictionary of plot data.</td></tr>
<tr data-name="plot_infl"><td><a href="reference/plot_infl.html"><code>plot_infl</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>plot.infl.rma.uni</td><td><a href="verification.html#plots_infl">17 of the 17 R cases matched, 0 did not; 3 of the 17 are R errors, which Python also raised with the same text in 3</a> (R cases: 17)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="plot_gosh"><td><a href="reference/plot_gosh.html"><code>plot_gosh</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>plot.gosh.rma</td><td><a href="verification.html#plotdat_plot_gosh">196 of the 196 compared R cases matched, 0 did not; 28 of the 196 are R errors, which Python also raised with the same text in 28; first comparison 139 of 196</a> (R cases: 196)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="plot_cumul"><td><a href="reference/plot_cumul.html"><code>plot_cumul</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>plot.cumul.rma</td><td><a href="verification.html#plots_cumul">35 of the 35 R cases matched, 0 did not; 7 of the 35 are R errors, which Python also raised with the same text in 7</a> (R cases: 35)</td><td>Not called here (needs inputs this page does not build).</td></tr>
<tr data-name="plot_profile"><td><a href="reference/plot_profile.html"><code>plot_profile</code></a></td><td><span class="badge ok" title="Measured">Measured</span></td><td>plot.profile.rma</td><td><a href="verification.html#profmat_plot_profile">260 of the 260 compared R cases matched, 0 did not; 0 of the 260 are R errors, which Python also raised with the same text in 0; first comparison 200 of 260</a> (R cases: 260)</td><td>Not called here (needs inputs this page does not build).</td></tr>
</tbody></table>
<p>Not covered by the recorded plot comparison: qqnorm envelope=TRUE and gosh random subsets (R RNG); funnel of trimfill, selmodel and rma.ls objects; forest of rma.mv, ls, glmm and selmodel objects; preddist; forest showweights="rowsum"; plot.permutest, plot.vif, plot.rma.mv and plot.rma.glmm; the profile computation that feeds plot.profile; forest(order=vector).</p>
```

```{toctree}
:hidden:
:maxdepth: 1

plots/forest
plots/funnel
plots/radial
plots/labbe
plots/baujat
plots/qqnorm
plots/regplot
plots/cumul
plots/influence
plots/profile
plots/gosh
plots/plotrma
plots/forest-het
plots/forest-subgroups
plots/forest-multici
plots/forest-textpos
plots/forest-superscript
plots/forest-grouped
plots/orchard
plots/caterpillar
plots/exact-ci
plots/aggregated
plots/missing
```

## More plot pages

```{raw} html
<p>These pages go with the plots of the R <code>metafor</code> project: each one fits the same models in Python and R, draws the figure with both, and tabulates the numbers behind it.</p><table class="ref aidx"><thead><tr><th>Plot page</th></tr></thead><tbody>
<tr><td><a href="plots/labbe-plot.html">L&#x27;Abbe Plot</a></td></tr>
<tr><td><a href="plots/forest-plot-revman.html">Forest Plot in RevMan Style</a></td></tr>
<tr><td><a href="plots/funnel-plot-with-limit-estimate.html">Funnel Plot with Limit Estimate</a></td></tr>
<tr><td><a href="plots/contour-enhanced-funnel-plot-2.html">Contour-Enhanced Funnel Plot 2</a></td></tr>
<tr><td><a href="plots/forest-plot-bmj.html">Forest Plot in BMJ Style</a></td></tr>
<tr><td><a href="plots/forest-plot-orchard-style.html">Forest Plot in Orchard Style</a></td></tr>
<tr><td><a href="plots/gosh-plot.html">GOSH Plot</a></td></tr>
<tr><td><a href="plots/permutation-distribution.html">Plot of a Permutation Distribution</a></td></tr>
<tr><td><a href="plots/profile-likelihood-multilevel.html">Profile Likelihood Plots for Multilevel Models</a></td></tr>
</tbody></table>
```

```{toctree}
:hidden:
:maxdepth: 1

plots/labbe-plot
plots/forest-plot-revman
plots/funnel-plot-with-limit-estimate
plots/contour-enhanced-funnel-plot-2
plots/forest-plot-bmj
plots/forest-plot-orchard-style
plots/gosh-plot
plots/permutation-distribution
plots/profile-likelihood-multilevel
```
