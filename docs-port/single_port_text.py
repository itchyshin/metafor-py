"""Python-site-only text for the plot pages and the worked examples; the generators use these in place of the three-way text.

PLOT_PY_DIFFS      id -> list of parity notes (R and Python only), one per list item
PLOT_PY_SHOWS      id -> replacement for the "shows" caption (empty: no caption names another language)
PLOT_PY_HELPERS    the helper sentence for the Python script
PLOT_PY_MISSING_REASON  reason shown for the "missing" plot
EX_PY_FIELDS       (example id, field) -> replacement value, written against the text after EX_TEXT_FIX
"""

_NONE = "No difference is recorded in the figure notes. The two figures were not compared point by point."
_TEXTSTYLE = ("Python draws bold text and cex-scaled tick labels only through a small helper in the script (`scripts/py/textstyle.py`), "
              "because the Python renderer ignores R's `font` setting and leaves tick labels at its default size.")

PLOT_PY_DIFFS = {
    "forest": [
        "Both scripts set the x label to Risk Ratio and the last header to Risk Ratio [95% CI], and the figures show these. Without those arguments the default in Python is Observed Outcome (x label) and Estimate [95% CI] (header).",
        "R draws the column headers in bold, Python in a plain weight, and Python uses smaller type for the row text.",
    ],
    "funnel": [
        "Python: with the legend turned on, the drawing code stores the legend labels under a different key than it reads. The Python script copies the key before drawing (three lines); the drawing code itself still needs the fix.",
        "The standard error axis has the same ticks in R and Python (0, 0.182, 0.365, 0.547, 0.73); none of them is a round number, in R as well.",
        "The x axis label is Log Risk Ratio in both; each script sets it. Without that argument Python would print Observed Outcome.",
        "Python: the legend writes the p-value ranges with <= (R draws the single symbol ≤), and the Studies entry shows a pale open circle where R shows a black dot like the points in the plot.",
    ],
    "radial": [
        "Python leaves a large empty band above the data and places the arc scale far to the right of the panel. The content is the same (line, band, arc labels); the layout differs from R.",
        "R also leaves white space above the plot area, because its plot region is not square.",
    ],
    "labbe": [_NONE],
    "baujat": [_NONE],
    "qqnorm": [
        "Python titles the plot Normal Q-Q Plot. The R script sets the title Random-Effects Model; the Python script does not pass a title, so it was not changed.",
    ],
    "regplot": [
        "The y label is Risk Ratio (log scale) in both, set in each script. The tick at 1 reads 1 in Python and 1.0 in R.",
        "The moderator is chosen differently. R takes the name (mod=\"ablat\"). Python counts the intercept as column 1, so its script uses mod=2; mod=1 would draw the intercept as a flat line with no bubbles.",
    ],
    "cumul": [
        "In the forest figure both scripts set the x label to Risk Ratio (log scale) and the header to Author(s) and Year with Risk Ratio [95% CI]; the figures show these labels. Without them Python prints Overall Estimate and Estimate.",
        "Second figure: the x label is Risk Ratio in R and Overall Estimate in Python; the scripts do not set it for this figure.",
        "Second figure: the first point (tau squared = 0) sits far to the left of the later path in both. This is how R draws it.",
    ],
    "influence": [
        "R and Python draw the eight panels in a 4 by 2 grid.",
        "The R script sets its own 4 by 2 grid (layout=NULL with par(mfrow=c(4,2))) to match Python.",
    ],
    "profile": [
        "The first grid point (tau squared = 0) has a very low value (about -71) that stretches the vertical axis and squashes the peak. R draws it the same way, and so does Python.",
        "R joins the points with a line. Python draws the points only: the recorded call asks for points joined by a line, but the drawing code has no option for it and the script cannot change it. Both figures carry the title Profile Plot for tau^2; it is R's default title, and the R script does not set one.",
    ],
    "gosh": [
        "Python labels the x axis Overall Estimate. R labels it Log Risk Ratio. The scripts do not set a label.",
    ],
    "plotrma": [
        "In both the fourth panel is the standardised residuals by study, not a normal quantile plot. The R default is the residual plot; a quantile panel needs qqplot=True in Python.",
        "The forest panel is on the log scale (no back-transformation), so it differs from the stand-alone forest page on purpose.",
        "Python's forest panel uses a smaller font. The forest header reads Study in both.",
        "Labels differ. R: forest header Log[RR] [95% CI], forest x label Log Risk Ratio. Python: header Estimate [95% CI], x label Observed Outcome. The residual panel x label is Study in both.",
        "The residual axis of the R panel shows labels 1 to 10 and 12 and leaves out 11, as base R thins axis labels that would overlap; Python labels all 13 studies.",
        "Python: in the forest panel the interval line of the second-to-last row runs through its annotation text. The function takes no option to move it.",
    ],
    "forest-het": [
        "The two figures use the same fit and give the same numbers (pooled risk ratio 0.49 [0.34, 0.70]; Q = 152.23, I-squared = 92.2%, tau-squared = 0.3132).",
        "The heterogeneity line is plain text in both, so I2 and tau2 are written without superscripts or Greek letters, and its p-value part is the fixed string \"p < 0.0001\" (the actual value is far smaller).",
        "Python has wider outer margins and its axis title sits farther below the tick labels.",
        "Headers and group headings are bold in both.",
        _TEXTSTYLE,
    ],
    "forest-subgroups": [
        "The two figures show the same estimates (group summaries 0.65, 0.38 and 0.58; all trials 0.49; QM = 1.77 on 2 degrees of freedom, p = 0.41), and both read the degrees of freedom from the fitted model.",
        "The group headings are bold italic in both R and Python.",
        _TEXTSTYLE,
        "Python uses the same row layout but wider outer margins and leaves more blank space below the axis title.",
        "R takes the subgroup fits with `subset=`, Python the same through a logical mask; the subgroup test uses `mods=~alloc` in R and two indicator columns in Python (same test, same result).",
    ],
    "forest-multici": [
        "Both figures give the same intervals (pooled 0.49 [0.31, 0.78] at 99%).",
        "The 80% segments are added with line primitives after one forest call, the same in R and Python. For Comstock & Webster, 1969 the 80% interval ends almost exactly at the axis limit, so in both figures the thick line covers most of the arrowhead of the 95% interval.",
        "Python has wider outer margins and its axis title sits farther below the tick labels; the arrowhead is drawn with a slightly different size in each. The key is placed at the same data coordinates in both.",
        _TEXTSTYLE,
    ],
    "forest-textpos": [
        "Same fit and same numbers in both.",
        "The annotation column is right-aligned at x = -4 in both, so the numbers end just left of the plot panel.",
        "Python has wider outer margins and its axis title sits farther below the tick labels. Headers and group headings are bold in both.",
        _TEXTSTYLE,
    ],
    "forest-superscript": [
        "The main difference is how the superscript is made. R uses plotmath expressions as study labels (true superscripts). Python passes the label as a matplotlib mathtext string (`Aronson$^{1}$`), which also draws a true superscript.",
        "Other differences, as in the other forest plots: Python has wider outer margins and its axis title sits farther below the tick labels.",
        _TEXTSTYLE,
        "All numbers match.",
    ],
    "forest-grouped": [
        "Both fits give the same pooled estimate (0.368, 95% interval 0.179 to 0.557) and the same variance components (0.0807 between studies, 0.1545 within studies), printed separately from each fit and checked against R; the figures themselves do not print these numbers (`annotate=FALSE`), so they show only the diamond near 0.37.",
        "The Python figure uses a different font, wider outer margins and a large blank band above the header, and its diamond sits close to both the last estimate of study 17 and the axis.",
        "In both figures the \"Study\" header sits directly on the header rule, as R places it.",
        _TEXTSTYLE,
        "The R figure keeps the interval lines to the axis limit of 4 and none runs off it.",
    ],
    "orchard": [
        "The two figures use the same fits (one REML fit per group), the same fixed offsets and the same axis limits, and the pooled values agree.",
        "The differences are the shape of the arrow heads and cap ticks, line widths, fonts (R uses a Helvetica-like face, Python uses DejaVu) and the size of the margins: the Python figure leaves more space to the left of the band labels and leaves a blank band at the top while its axis title sits close to the bottom edge.",
        "The band labels are bold in both. " + _TEXTSTYLE,
        "The rule at the top is drawn one row higher than the default (`top=2`) so that it clears the first band label. Python needs `slab=np.nan` and `colci=[None]*k` to mean R's `NA`.",
        "This recipe fits each group separately; a single multilevel model with group-specific variances, as used for large data sets, was not tried.",
    ],
    "caterpillar": [
        "Same data, same sort order (by estimate), same axis range and ticks, and the same pooled value in both.",
        "The differences are the size of the arrowheads at the clipped intervals, and the fonts, margins and position of the pooled-estimate label.",
        _TEXTSTYLE,
        "The row labels are hidden in both (`slab=NA` in R, `np.nan` in Python).",
    ],
    "exact-ci": [
        "Both figures compute the same 13 exact intervals, each by its own route (R `fisher.test`; Python `scipy.stats.contingency.odds_ratio` with `kind=\"conditional\"`), and they agree to the two decimals printed.",
        "The Python script needs SciPy, which the package itself does not wrap; fonts, line weights and margins differ.",
        "In the R figure the \"(exact)\" row labels and their numbers are red like their dots and intervals; in Python all row text is black, because its renderer applies `col` to points and lines but not to the text columns, so there only the marker colour and the \"(exact)\" suffix tell the rows apart.",
        "Headers are bold in both. " + _TEXTSTYLE,
        "This figure is 9 x 9 in (26 rows), not the 9 x 7 in used for other forest plots.",
        "An exact pooled estimate from `rma.glmm(model=\"CM.EL\")` is not drawn in either figure, because that R model needs the BiasedUrn package, which is not installed in the R library used here.",
    ],
    "aggregated": [
        "The aggregated estimates, their intervals and the pooled value (0.37, 95% CI 0.18 to 0.56) agree in R and Python.",
        "The differences are fonts, line weights and margins; the x axis title sits farther from the ticks in Python.",
        "The column headers are bold in both. " + _TEXTSTYLE,
        "Both take the marginal covariance with `vcov(res, type=\"obs\")`; the multilevel model is written as a formula in R and as the string `\"~ 1 | study/esid\"` in Python.",
    ],
    "missing": [
        "This figure exists in R only so far. In Python, `na_action` is no longer a working argument of `rma()` (it is disregarded with a warning); the option is set with `metafor.set_na_action(\"na.pass\")`, the counterpart of R's `options(na.action = \"na.pass\")`.",
        "With that option set, the Python forest function keeps a row for each study with a missing estimate (checked on a six-study example with one missing estimate: rows 1 to 6, against 1 to 5 under `\"na.omit\"`). The Python figure for this page has not been drawn yet, so the two figures are not compared here.",
    ],
}

PLOT_PY_SHOWS = {}

PLOT_PY_HELPERS = ("The Python script on this page imports a small helper, <code>textstyle.py</code>, which sits in the same scripts folder.")

PLOT_PY_MISSING_REASON = ("The Python forest function now keeps a row for each study with a missing estimate when the option is set with metafor.set_na_action(\"na.pass\") "
                          "(the counterpart of R's options(na.action = \"na.pass\")); the Python figure for this page has not been drawn yet.")

EX_PY_FIELDS = {
    # escalc-rr-bcg
    ("escalc-rr-bcg", "data_access"): "dat.bcg comes from the R package metadat (version 1.6.0) in your own installation; no data are bundled here, and no rows are printed on this page. In R, export it once with write.csv(metadat::dat.bcg, 'export/dat.bcg.csv', row.names = FALSE). Python: load_metadat('dat.bcg', dir='export').",
    ("escalc-rr-bcg", "notes"): "All 26 rows compare against R metafor 5.3-4 reference output at full precision. Maximum absolute difference over the 26 values: Python 4.66e-15 (the differences in the table are computed from the full-precision values, so they cannot be reproduced from the 15 digits printed in the table). The printed 4-digit tables match the R text. escalc has no iterative fit, so there is no control argument (threshold, maxiter) to set. The Python block was run exactly as shown and its output is pasted unchanged. The R block is the equivalent call; the R reference printed the full data frame, and only the yi and vi columns are shown here.",

    # escalc-smd-normand
    ("escalc-smd-normand", "data_access"): "The data come from your own installation of the R package metadat (dat.normand1999); no data are bundled with this page and no rows are shown here. In R, export them once with write.csv(metadat::dat.normand1999, \"export/dat.normand1999.csv\", row.names = FALSE). Then load them with load_metadat(\"dat.normand1999\", dir=\"export\") in Python.",
    ("escalc-smd-normand", "r_source"): "Reference values are real R metafor 5.3-4 output (R 4.6.0). Per-study quantities (yi, vi, sei, zi, pval, ci.lb, ci.ub) and the rma quantities (tau2, se of tau2, I2, H2, Q, Q p-value, pooled estimate, se, z, p, ci.lb, ci.ub) are the 5.3-4 reference values at full precision; the rma reference was fitted with control = list(threshold = 1e-12, maxiter = 1000), the same control used in the R and Python code above. The 95% prediction interval has no full-precision 5.3-4 value; only the 4-decimal text printed by 5.3-4 (-2.3821, 1.3079) is available, so those two rows are compared after rounding and the differences shown (about 6e-6 and 2e-5) are within the 5e-5 rounding of the printed reference. The R output block on this page comes from a live run of R metafor 5.0-1 (the version installed locally, not 5.3-4) and is a cross-check only: with the same control its tau^2 agrees with the 5.3-4 reference to the digits printed above.",
    ("escalc-smd-normand", "not_verified"): [
        "The 95% prediction interval is verified only to the 4 decimals printed by R metafor 5.3-4 (-2.3821 and 1.3079), not at full precision.",
        "The R output block is from R metafor 5.0-1, not 5.3-4, so the console text of the R block is not a 5.3-4 result.",
    ],
    ("escalc-smd-normand", "notes"): "The Python rma fit uses control threshold 1e-12 and maxiter 1000, the same as the R metafor 5.3-4 reference fit. With this control the largest absolute differences from the reference are 3.1e-14 for tau^2, 1.8e-14 for z and 1.6e-14 for the pooled confidence limits (smaller for the pooled estimate, its se and p), and 9.9e-14, 8.4e-13 and 3.1e-12 for I^2, H^2 and Q (Q = 123.7). A live R 5.0-1 fit with the same control also gives tau^2 = 0.79084291375084. Per-study rows report the maximum over the nine studies: the largest absolute difference is 3.9e-13 (zi), and the largest relative differences are 2.6e-13 (ci.ub) and 2.0e-12 (pval); the largest relative difference in any full-precision row of the table is 1.99e-12 (Python), in the per-study p-values, which is agreement to about 12 significant digits. The two prediction-interval rows are compared with R's printed text (4 decimals) and differ by up to 1.70e-5 relative, which is that rounding. The code blocks are the exact scripts that were run, and each output block is the exact standard output of the run; the printed tables contain only computed columns. Python emits a warning on standard error that abs(yi) > 2 for some studies (not part of the output block); the R 5.0-1 run with append = FALSE printed no such warning.",

    # leave1out-bcg
    ("leave1out-bcg", "data_access"): "The data are dat.bcg from the R package metadat; the example page ships no dataset rows. In R, load them with data(dat.bcg, package = \"metadat\") (or library(metadat)). In Python, first write your own metadat copy to a CSV file once in R, write.csv(metadat::dat.bcg, \"metadat-csv/dat.bcg.csv\", row.names = FALSE), then read it with load_metadat as shown. Effect sizes come from escalc(RR), followed by rma (REML, default control settings).",
    ("leave1out-bcg", "r_source"): "R metafor 5.3-4 reference output. Numeric comparison rows: full-precision values from the 5.3-4 reference run for leave1out(res) (case REML/na.omit/l1o), leave1out(res, transf=exp) (REML/na.omit/l1o-exp) and leave1out(res, cluster=alloc) (REML/na.omit/l1o-cluster). The R printed table shown above is the 5.3-4 printed text for leave1out(res), rounded to 4 decimals. That reference run called rma(yi, vi, data) with R's default control settings (no control argument), exactly as in the code on this page, so no control argument is needed in the Python code. As a cross-check only, the printed text for the transf=exp and cluster variants was also reproduced with a local R install running metafor 5.0-1 (R 5.0-1, not 5.3-4); no number from that run is used in the comparison.",
    ("leave1out-bcg", "notes"): "Comparison values are full-precision vectors, one entry per left-out trial (13) or allocation group (3: alternate, random, systematic); every row carries R provenance and all rows are 5.3-4 full precision. The R and Python values were both computed with default rma() control settings, and the Python numbers were recomputed from the code shown on this page. Largest absolute difference vs R metafor 5.3-4: Python 4.26e-13, in the Q row of the cluster=alloc table (Q from 28.3 to 135.6; Python's largest difference in the Q row of the main table is 3.98e-13). These differences are at the level of floating-point rounding. With transf=exp the se is NA in R 5.3-4, and Python's printed table has no se column, so the se row for transf=exp in the comparison table is all NA and no numeric comparison was made for it. Row labels follow R: -1 ... -13, or -alternate, -random, -systematic for cluster. Python str() reproduces the R 5.3-4 printed text exactly for the main table.",

    # regtest-ranktest-bcg
    ("regtest-ranktest-bcg", "data_access"): "The data are the BCG vaccine trials, dat.bcg, from the R package metadat (1.6.0). No rows are shown or bundled here. In R, dat.bcg is available after library(metadat). For Python, export it once with write.csv(metadat::dat.bcg, \"export/dat.bcg.csv\", row.names = FALSE), then load it with load_metadat(\"dat.bcg\", dir=\"export\").",
    ("regtest-ranktest-bcg", "notes"): "With the same control (threshold = 1e-12, maxiter = 1000) used in the R reference fit, Python agrees with R metafor 5.3-4 for all 13 compared quantities. The largest absolute difference is 5.2e-15 and the largest relative difference is 9.8e-15. The reference values carry 15 significant digits, so differences of this size are at the limit of what can be compared. regtest and ranktest return a result object in Python, whose fields can be read either as rt.zval or as rt[\"zval\"] (both are used on this site), not R's formatted text.",

    # rma-moderators-bcg
    ("rma-moderators-bcg", "intro"): "This example fits a mixed-effects meta-regression to the BCG vaccine trials, with absolute latitude (ablat) and publication year as moderators, using REML. It then runs a Wald test of the latitude coefficient alone and predicts the effect at latitude 30 and year 1950.",
    ("rma-moderators-bcg", "data_access"): "The dat.bcg data set is not bundled. It comes from your own installation of the R package metadat: export it once with write.csv(metadat::dat.bcg, 'export/dat.bcg.csv', row.names = FALSE), then load it with load_metadat(\"dat.bcg\", dir=\"export\") in Python. In R, library(metadat) provides dat.bcg directly. No data rows are printed on this page.",
    ("rma-moderators-bcg", "notes"): "The reference output for this model was produced with R's default control settings, so the Python and R code on this page both use the default control. Against the full-precision R 5.3-4 values, Python differs by 4.8e-11 for the intercept, at most 2.6e-14 for the two slopes and 4.6e-13 for tau2. Live R 5.0-1 with default control reproduces the R 5.3-4 coefficients to within 3.1e-15 and tau2 to within 4.2e-17. Refitting with the tighter control used in the other examples changes the intercept and tau2 in Python, and then the printed intercept and QM no longer match the R 5.3-4 text, so that control is not used here. Differences in rows with printed R values reflect R's rounding of the printed text.",

    # rma-reml-confint-predict-bcg
    ("rma-reml-confint-predict-bcg", "intro"): "A random-effects model is fitted to the 13 BCG vaccine trials on the log risk ratio scale with REML, using the fitting control threshold=1e-12 and maxiter=1000 in R and in Python. The confidence interval for tau^2 (and the derived tau, I^2 and H^2) is then computed, and the pooled effect is back-transformed to a risk ratio with a prediction interval. The Python text output is identical to the R metafor 5.3-4 reference output, and the numbers agree to within 2.6e-13.",
    ("rma-reml-confint-predict-bcg", "data_access"): "The BCG data (dat.bcg) are not bundled. They come from your own installation of the R package metadat. Export them once in R with write.csv(metadat::dat.bcg, \"export/dat.bcg.csv\", row.names = FALSE, na = \"NA\"), then read them with load_metadat (Python), pointing dir at the folder that holds the CSV. No data rows are shown on this page.",
    ("rma-reml-confint-predict-bcg", "notes"): "Every comparison row has an R 5.3-4 full-precision counterpart (field R provenance). Python uses the same control as the R reference (threshold=1e-12, maxiter=1000); with that control the largest absolute difference is 2.6e-13, in Q (QE). As a cross-check only, a live R 5.0-1 run with the same control gave the same printed text and the same estimate and tau^2 (-0.71453234215814 and 0.313243258136486 to 15 significant digits); this run is not part of the table.",
}
