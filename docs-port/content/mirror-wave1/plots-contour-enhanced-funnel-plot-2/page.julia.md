# Contour-enhanced funnel plot with precision on the vertical axis

## Description

A funnel plot shows each study's effect size against a measure of its size or precision. With no bias, small studies scatter widely at the bottom
and large studies cluster tightly at the top, so the points form a funnel around the true effect. Publication bias, among other things, can make the funnel lopsided.

A contour-enhanced funnel plot adds shaded regions that mark where an effect would be statistically significant at the 10, 5 and 1 percent level
(Peters et al., 2008). The shading helps with a question that a plain funnel cannot answer: where do the missing studies lie? If the empty
part of the funnel falls in the white area, where results are not significant, selective reporting of significant findings is a plausible reason for the gap. If the empty
part falls in a shaded area, other causes of asymmetry, such as differences in study quality or true heterogeneity, become more plausible.

This page draws such a plot with precision (1 divided by the standard error) on the vertical axis, so that the most precise trials sit at the top and the contours bend
away from the no-effect line like a pair of horns. The data are the 17 randomised trials of injected killed whole-cell cholera vaccines in the data set
`dat.graves2010` (the trials of the Cochrane review by Graves et al., 2010), analysed as log odds ratios of cholera in vaccinated against control groups. The page runs in R metafor 5.3-4 and metafor for Julia. The figure is drawn by each language's own plotting code, so fonts and line weights differ a little; the numbers underneath are compared exactly.

Versions: R metafor 5.3-4, Julia Metafor. Data: the metadat package for R, Metadat.jl for Julia.

## Steps

1. Read the trial counts and compute the log odds ratio and its sampling variance for each trial with `escalc`.
2. Fit a random-effects model by REML. The funnel is drawn from the fitted model, so it is centred on the no-effect line (`refline = 0`) and the contours show significance against zero.
3. Draw the funnel with `yaxis = "seinv"` and the three significance levels. The `shade` argument gives the colour of each band from the non-significant centre outwards; `back` is the colour of the most significant region.
4. Run the regression test for funnel asymmetry, which regresses the effect sizes on their standard errors, as a number to go with the picture.
5. Compare all numbers with R.

### Julia

```julia
# Contour-enhanced funnel plot with precision on the vertical axis (cholera vaccine trials)
using Metafor, Metadat
using Metafor: render_trace, funnel_trace

d = Metadat.dat_graves2010()   # columns: study, ai, n1i, ci, n2i

# Log odds ratio and sampling variance for each trial (counts: events and group sizes, vaccine vs placebo)
dat = escalc("OR"; ai = d.ai, n1i = d.n1i, ci = d.ci, n2i = d.n2i, data = d)

# Random-effects model (REML); the funnel plot is drawn from the fitted model
res = rma(dat.yi, dat.vi; method = "REML")

# Precision (1/se) on the vertical axis, shaded bands for p < .10, .05 and .01 around no effect (refline = 0)
r = funnel_trace(res; yaxis = "seinv", level = [90, 95, 99], refline = 0, legend = true,
                 xlim = [-3.2, 1.5], ylim = [0.01, 7], steps = 4, ylab = "Precision (1 / standard error)",
                 xlab = "Log odds ratio", back = "gray85", shade = ["white", "gray70", "gray45"])
render_trace(r.trace; file = "funnel_contour2_Julia.png", size = (700, 600))   # Makie writes 2 px per unit

# Small-study (Egger-type) regression test
rt = regtest(res; model = "rma", predictor = "sei")
# the test is returned as a result record; read its fields
println("z = ", rt.zval, ", p = ", rt.pval)
```

### R

```r
# Contour-enhanced funnel plot with precision on the vertical axis (cholera vaccine trials)
library(metafor)

# Log odds ratio and sampling variance for each trial (counts: events and group sizes, vaccine vs placebo)
dat <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.graves2010)

# Random-effects model (REML); the funnel plot is drawn from the fitted model
res <- rma(yi, vi, data = dat, method = "REML")

# Precision (1/se) on the vertical axis, shaded bands for p < .10, .05 and .01 around no effect (refline = 0)
png("funnel_contour2_R.png", width = 7, height = 6, units = "in", res = 150)
funnel(res, yaxis = "seinv", level = c(90, 95, 99), refline = 0, legend = TRUE,
       xlim = c(-3.2, 1.5), ylim = c(0.01, 7), steps = 4, ylab = "Precision (1 / standard error)",
       xlab = "Log odds ratio", back = "gray85", shade = c("white", "gray70", "gray45"))
dev.off()

# Small-study (Egger-type) regression test
rt <- regtest(res, model = "rma", predictor = "sei")
rt
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results (`contour2.R`, `contour2.jl`) run these snippets
and additionally write the numbers to a results file.

## Results

### The figures

Julia:

![Contour-enhanced funnel plot drawn in Julia](funnel_contour2_Julia.png)

R:

![Contour-enhanced funnel plot drawn in R](funnel_contour2_R.png)

### Numbers behind the figure

| Effect sizes (log odds ratio) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Number of trials | 17 | 17 | 0 | ok |
| Sum of the log odds ratios | -16.1285 | -16.1285 | 3.6e-14 | ok |
| Sum of the sampling variances | 1.78171 | 1.78171 | 3.8e-15 | ok |
| Smallest precision (1 / standard error) | 1.30891 | 1.30891 | 2.0e-15 | ok |
| Largest precision (1 / standard error) | 6.36563 | 6.36563 | 1.8e-15 | ok |

| Random-effects model (REML) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.803071 | -0.803071 | 0 | ok |
| Standard error | 0.0815361 | 0.0815361 | 6.9e-17 | ok |
| tau^2 | 0.0452011 | 0.0452011 | 5.6e-17 | ok |
| I^2 (percent) | 43.5169 | 43.5169 | 4.3e-14 | ok |
| Q statistic | 32.9867 | 32.9867 | 4.3e-14 | ok |
| Log-likelihood | -8.63297 | -8.63297 | 1.8e-15 | ok |

| Trials inside each shaded contour (two-sided) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Trials with p < 0.10 | 15 | 15 | 0 | ok |
| Trials with p < 0.05 | 15 | 15 | 0 | ok |
| Trials with p < 0.01 | 13 | 13 | 0 | ok |

| Regression test for funnel asymmetry (predictor: standard error) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| z value | -2.96123 | -2.96123 | 9.3e-15 | ok |
| p value | 0.00306414 | 0.00306414 | 8.3e-17 | ok |
| Slope on the standard error | -2.63173 | -2.63173 | 8.9e-15 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Julia value for 17 quantities. The largest absolute difference from R in any of them is 4.3e-14;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder
and written to `results_R.json` and `results_Julia.json`. The two figures were also compared by eye: the points, the contour curves, the shading and the legend
text agree; only fonts, marker sizes and the legend box differ.

## How to read it

- **The funnel.** The pooled log odds ratio is -0.803 (odds ratio 0.45), so the vaccine is associated with lower odds of cholera. Most points lie to the left of the no-effect line.
- **The contours.** 15 of the 17 trials lie outside the 10 percent contour, 15 outside the 5 percent contour and 13 outside the 1 percent contour, in other words nearly all trials are individually significant.
  The white wedge in the middle, where an estimate would not be significant, contains only 2 trials.
- **What the empty space says.** No trial lies to the right of the no-effect line. The empty right half includes the white wedge, where small trials with weak or null results would
  fall if they had been run and reported, so selective publication is one reasonable explanation for the asymmetry. It is not the only one: if the vaccine truly protects, trials with harmful and
  significant results (the shaded area on the right) are not expected either, and with 17 trials and real heterogeneity (I^2 about 44 percent) other explanations stay open.
  Read the plot as a prompt for that question, not as an answer.
- **The regression test.** The test for funnel asymmetry gives z = -2.96, p = 0.0031, which points the same way as the picture.
- **Axis limits.** With precision on the vertical axis, a standard error of zero would sit at infinity, so the lower limit has to be a small positive number (here 0.01). The tick labels
  come from `steps = 4` evenly spaced values between the limits, which is why they are not round numbers. The limits (-3.2 to 1.5 and 0.01 to 7) were chosen by eye to hold all 17 points
  and are not tuned to other data: change `xlim` and `ylim` for other data sets.
- **Choice of shading.** `shade` colours the central non-significant wedge and the two bands next to it (10 to 5 percent, then 5 to 1 percent); `back` colours everything beyond the 1 percent contour.
  Here the 5 to 1 percent band is the darkest and the outer region is a light grey, so shade does not simply darken towards the edge. Any colours work if the four regions stay distinguishable from each other and from the black points.

## Not yet available

Three graphics settings that R accepts through its plotting system are not available in Julia: `xaxs = "i"` and `yaxs = "i"` (axes that end exactly at the limits, with no padding), and
`las = 1` (horizontal tick labels). I tested them by passing each to `funnel_trace` in Julia; Julia stopped with a MethodError (no matching keyword).
Neither figure above uses these settings, so each has a small margin beyond the limits on each axis and vertical y-axis labels in R. I also ran R with `xaxs = "i"`, `yaxs = "i"` and `las = 1`; it accepted them and the axes then ended exactly at the limits, which Julia cannot do.

The line-type argument `lty` is different: `funnel` in R and `funnel_trace` in Julia both accept it, so it is not missing. I drew the same funnel with `lty = 0` in each language.
In R this removes the boundary lines of the contours. In Julia the boundary lines and the no-effect line were still drawn, as thin solid lines instead of dotted ones, so `lty = 0` does not hide them there.
The figures on this page use the default line type. Nothing else on this page is missing.

## Credit

Inspired by the "Contour-Enhanced Funnel Plot 2" page of the metafor project wiki (https://www.metafor-project.org/doku.php/plots:contour_enhanced_funnel_plot_2); see the original for the R version.
The idea of contour-enhanced funnel plots is from Peters, Sutton, Jones, Abrams and Rushton (2008), Journal of Clinical Epidemiology, 61(10), 991-996. The trial data are those summarised by
Graves, Deeks, Demicheli and Jefferson (2010), Cochrane Database of Systematic Reviews, 8, CD000974. The code, text and figures on this page were written for this project.
