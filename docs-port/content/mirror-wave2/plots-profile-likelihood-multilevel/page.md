# Profile likelihood plots for multilevel models

## Description

A profile likelihood plot shows how the log-likelihood of a model changes as one variance component is moved away from its estimate while everything else is re-estimated. The curve says how well
the data pin down that component: a sharp peak means the component is well determined, a flat or one-sided curve means it is not. The points where the curve falls below the maximum by half the
95% chi-square quantile (the cut-off line, 1.92 log-likelihood units) are the limits of the profile likelihood confidence interval, which is what `confint` reports for a variance component.

The single-component case is shown for a random-effects model (`rma`) on the page "Profile likelihood plots" and for the three-level model on the Konstantopoulos (2011) page. This page covers
what those pages do not: a model with **several** variance components profiled in one call, drawn as one figure with one panel per component, and a multivariate model where the components are variances
(`tau2`) and a correlation (`rho`) of an unstructured covariance matrix. The two models:

- the three-level model of the `dat.konstantopoulos2011` data set (56 effect sizes from schools nested in 11 districts), `random = ~ 1 | district/school`, with two variance components (`sigma2`);
- the multivariate model of the `dat.berkey1998` data set (5 trials, 10 rows, two outcomes per trial, attachment loss AL and probing depth PD, with a known sampling covariance matrix), `random = ~ outcome | trial`
  with `struct = "UN"`, fitted by ML, with two variances and one correlation.

The same steps run in R metafor 5.3-4, metafor for Python and metafor for Julia. The data are read with the metadat companion packages; no rows are printed here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the three-level model with `rma.mv`.
2. Call `profile` without naming a component: every variance component is profiled, and the result holds one profile per component. Draw them with `plot`, with `cline = TRUE` for the cut-off line.
3. Get the confidence interval of each component with `confint` and check that it is where the profile crosses the cut-off line.
4. Fit the multivariate model, profile its three components in one call, and draw them.
5. Profile one component alone (the correlation) over a chosen range with `xlim` and `steps`.
6. Compare the numbers behind the curves across the three languages.

### R

```r
# Profile likelihood plots for multilevel models: schools in districts, and two outcomes per trial
library(metafor)

# Part 1: three-level model (56 effect sizes, schools nested in 11 districts)
dat <- dat.konstantopoulos2011
res <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat)
res

# With no component named, profile() profiles every variance component: here the district and the school variance
sav <- profile(res, progbar = FALSE, plot = FALSE)
png("profile_three_level_R.png", width = 9, height = 4.5, units = "in", res = 200)
par(mfrow = c(1, 2))
plot(sav, cline = TRUE)           # cline = TRUE adds the cut-off line used for a profile likelihood confidence interval
dev.off()

# The confidence interval of each variance component is where the profile crosses that cut-off line
ci1 <- confint(res, sigma2 = 1)
ci2 <- confint(res, sigma2 = 2)
ci1; ci2

# Part 2: two outcomes per trial (Berkey et al.), unstructured covariance matrix of the random effects
datb <- dat.berkey1998
V <- bldiag(lapply(split(datb[, c("v1i", "v2i")], datb$trial), as.matrix))
resb <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = datb, method = "ML")
resb

# Three components: the two variances (tau2) and the correlation (rho) of the random effects
savb <- profile(resb, progbar = FALSE, plot = FALSE)
png("profile_multivariate_R.png", width = 12, height = 4.5, units = "in", res = 200)
par(mfrow = c(1, 3))
plot(savb, cline = TRUE)
dev.off()

# Profile one component alone, here the correlation, over a chosen range
sav_rho <- profile(resb, rho = 1, xlim = c(-0.5, 0.99), steps = 15, progbar = FALSE, plot = FALSE)
png("profile_rho_R.png", width = 6, height = 4.5, units = "in", res = 200)
plot(sav_rho, xlim = c(-0.5, 0.99), cline = TRUE)
dev.off()

# Confidence intervals of the three components of the multivariate model
ciT1 <- confint(resb, tau2 = 1)
ciT2 <- confint(resb, tau2 = 2)
ciR <- confint(resb, rho = 1)
ciT1; ciT2; ciR

# The same profiles drawn tidily with base graphics, from the profile object
tidy <- function(sav, labels, file, width) {
  png(file, width = width, height = 4.2, units = "in", res = 200)
  par(mfrow = c(1, length(labels)), mar = c(4.2, 4.2, 1, 1))
  for (i in seq_along(labels)) {
    part <- sav[[i]]
    plot(part[[1]], part$ll, type = "b", pch = 19, cex = 0.7, xlab = labels[i], ylab = "Log-likelihood", bty = "l")
    abline(v = part$vc, lty = 3, col = "gray50"); abline(h = c(part$maxll, part$maxll - qchisq(0.95, 1) / 2), lty = 3, col = "gray50")
  }
  dev.off()
}
tidy(sav, c("district variance", "school variance"), "profile_three_level_tidy_R.png", 9)
tidy(savb, c("variance, AL outcome", "variance, PD outcome", "correlation"), "profile_multivariate_tidy_R.png", 12)
```

### Python

```python
# Profile likelihood plots for multilevel models: schools in districts, and two outcomes per trial
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

# Part 1: three-level model (56 effect sizes, schools nested in 11 districts)
dat = mf.load_dataset("dat.konstantopoulos2011")
res = mf.rma_mv(dat["yi"], dat["vi"], random="~ 1 | district/school", data=dat)
print(res)

# With no component named, profile() profiles every variance component: here the district and the school variance
sav = mf.profile(res, progbar=False, plot=False)
p1 = mf.plot_profile(sav, cline=True)       # cline=True adds the cut-off line used for a profile likelihood confidence interval
p1["fig"].set_size_inches(9, 7); p1["fig"].savefig("profile_three_level_Python.png", dpi=200, bbox_inches="tight"); plt.close(p1["fig"])

# The confidence interval of each variance component is where the profile crosses that cut-off line
ci1 = mf.confint(res, sigma2=1)
ci2 = mf.confint(res, sigma2=2)
print(ci1); print(ci2)

# Part 2: two outcomes per trial (Berkey et al.), unstructured covariance matrix of the random effects
datb = mf.load_dataset("dat.berkey1998")
blocks = [np.array(datb.loc[datb["trial"] == t, ["v1i", "v2i"]]) for t in datb["trial"].unique()]
V = mf.bldiag(*blocks)
resb = mf.rma_mv(datb["yi"], V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=datb, method="ML")
print(resb)

# Three components: the two variances (tau2) and the correlation (rho) of the random effects
savb = mf.profile(resb, progbar=False, plot=False)
p2 = mf.plot_profile(savb, cline=True)
p2["fig"].set_size_inches(9, 10); p2["fig"].savefig("profile_multivariate_Python.png", dpi=200, bbox_inches="tight"); plt.close(p2["fig"])

# Profile one component alone, here the correlation, over a chosen range
sav_rho = mf.profile(resb, rho=1, xlim=(-0.5, 0.99), steps=15, progbar=False, plot=False)
p3 = mf.plot_profile(sav_rho, xlim=(-0.5, 0.99), cline=True)   # the same xlim as in the R call
p3["fig"].set_size_inches(6, 4.5); p3["fig"].savefig("profile_rho_Python.png", dpi=200, bbox_inches="tight"); plt.close(p3["fig"])

# Confidence intervals of the three components of the multivariate model
ciT1 = mf.confint(resb, tau2=1)
ciT2 = mf.confint(resb, tau2=2)
ciR = mf.confint(resb, rho=1)
print(ciT1); print(ciT2); print(ciR)

# The package's panels are plain; a tidier version of the same profiles, drawn with matplotlib from the profile object
def tidy(sav, labels, file, width):
    parts = sav["parts"]
    fig, axes = plt.subplots(1, len(parts), figsize=(width, 4.2))
    for ax, part, lab in zip(axes, parts, labels):
        key = next(k for k in ("sigma2", "tau2", "rho") if k in part)
        ax.plot(part[key], part["ll"], "o-", color="black", ms=4, lw=1)
        ax.axvline(part["vc"], ls=":", color="gray")                                   # the estimate
        ax.axhline(part["maxll"], ls=":", color="gray")                                # the maximum
        ax.axhline(part["maxll"] - 3.841458820694124 / 2, ls=":", color="gray")        # cut-off of the 95% interval
        ax.set(xlabel=lab, ylabel="Log-likelihood"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(file, dpi=200); plt.close(fig)

tidy(sav, ["district variance", "school variance"], "profile_three_level_tidy_Python.png", 9)
tidy(savb, ["variance, AL outcome", "variance, PD outcome", "correlation"], "profile_multivariate_tidy_Python.png", 12)
```

### Julia

```julia
# Profile likelihood plots for multilevel models: schools in districts, and two outcomes per trial
using Metafor, CairoMakie            # CairoMakie draws the figures
using Metafor: render_trace

# Part 1: three-level model (56 effect sizes, schools nested in 11 districts)
dat = load_dataset("dat.konstantopoulos2011")
res = rma_mv(dat.yi, dat.vi; random = "~ 1 | district/school", data = dat)
res

# With no component named, profile() profiles every variance component: here the district and the school variance
sav = profile(res; progbar = false, plot = false)
p1 = plot_profile(sav; cline = true)    # cline = true adds the cut-off line used for a profile likelihood confidence interval
render_trace(p1.trace; file = "profile_three_level_Julia.png", size = (900, 450))

# The confidence interval of each variance component is where the profile crosses that cut-off line
ci1 = confint(res; sigma2 = 1)
ci2 = confint(res; sigma2 = 2)
ci1; ci2

# Part 2: two outcomes per trial (Berkey et al.), unstructured covariance matrix of the random effects
datb = load_dataset("dat.berkey1998")
blocks = [Matrix{Float64}(hcat(datb.v1i[datb.trial .== t], datb.v2i[datb.trial .== t])) for t in unique(datb.trial)]
V = bldiag(blocks...)
resb = rma_mv(datb.yi, V; mods = "~ 0 + outcome", random = "~ outcome | trial", struct_ = "UN", data = datb, method = "ML")
resb

# Three components: the two variances (tau2) and the correlation (rho) of the random effects
savb = profile(resb; progbar = false, plot = false)
p2 = plot_profile(savb; cline = true)
render_trace(p2.trace; file = "profile_multivariate_Julia.png", size = (1200, 450))

# Profile one component alone, here the correlation, over a chosen range
sav_rho = profile(resb; rho = 1, xlim = (-0.5, 0.99), steps = 15, progbar = false, plot = false)
p3 = plot_profile(sav_rho; xlim = (-0.5, 0.99), cline = true)
render_trace(p3.trace; file = "profile_rho_Julia.png", size = (600, 450))

# Confidence intervals of the three components of the multivariate model
ciT1 = confint(resb; tau2 = 1)
ciT2 = confint(resb; tau2 = 2)
ciR = confint(resb; rho = 1)
ciT1; ciT2; ciR

# The package's panels are plain; a tidier version of the same profiles, drawn with Makie from the profile object
function tidy(sav, labels, file, size)
    fig = Figure(size = size)
    for (i, (part, lab)) in enumerate(zip(sav.parts, labels))
        key = first(k for k in ("sigma2", "tau2", "rho") if haskey(part, k))
        ax = Axis(fig[1, i]; xlabel = lab, ylabel = "Log-likelihood", xgridvisible = false, ygridvisible = false)
        scatterlines!(ax, Float64.(part[key]), Float64.(part["ll"]); color = :black, markersize = 6, linewidth = 1)
        vlines!(ax, [part["vc"]]; color = :gray, linestyle = :dot)                                  # the estimate
        hlines!(ax, [part["maxll"], part["maxll"] - 3.841458820694124 / 2]; color = :gray, linestyle = :dot)   # the maximum and the cut-off of the 95% interval
    end
    save(file, fig; px_per_unit = 2)
end
tidy(sav, ["district variance", "school variance"], "profile_three_level_tidy_Julia.png", (900, 420))
tidy(savb, ["variance, AL outcome", "variance, PD outcome", "correlation"], "profile_multivariate_tidy_Julia.png", (1200, 420))
```

These snippets run on their own once the package and its metadat companion are installed. The scripts that produced the saved results (`plots-profile-likelihood-multilevel.R`, `plots-profile-likelihood-multilevel.py`, `plots-profile-likelihood-multilevel.jl`) run these snippets and
additionally write the numbers to a results file. In Python the plot function is `mf.plot_profile(profile_object)` and in Julia `plot_profile(profile_object; ...)` (R calls `plot` on the profile object); both
return the recorded drawing, and Python's figure is a matplotlib figure while Julia's is drawn by CairoMakie.

## Figures

All variance components of the three-level model in one call (R, Python, Julia). The dotted horizontal lines are the maximum and the cut-off of the 95% confidence interval; the dotted vertical line is the estimate.

![Profiles of the two variance components, R](profile_three_level_R.png)

![Profiles of the two variance components, Python (package output)](profile_three_level_Python.png)

![Profiles of the two variance components, Julia (package output)](profile_three_level_Julia.png)

The three components of the multivariate model (R, Python, Julia):

![Profiles of tau2 (twice) and rho, R](profile_multivariate_R.png)

![Profiles of tau2 (twice) and rho, Python (package output)](profile_multivariate_Python.png)

![Profiles of tau2 (twice) and rho, Julia (package output)](profile_multivariate_Julia.png)

The correlation alone, profiled from -0.5 to 0.99 in 15 steps (R, Python, Julia):

![Profile of rho over a chosen range, R](profile_rho_R.png)

![Profile of rho over a chosen range, Python (package output)](profile_rho_Python.png)

![Profile of rho over a chosen range, Julia (package output)](profile_rho_Julia.png)

The package figures of Python and Julia show the right points and lines but are plain (see What each language provides). The tidier version of the same profiles below is drawn in each language from the profile
object with that language's own plotting code (base graphics, matplotlib, Makie), one panel per component in a row, with the component named on the axis:

![Tidy profiles, three-level model, R](profile_three_level_tidy_R.png)

![Tidy profiles, three-level model, Python](profile_three_level_tidy_Python.png)

![Tidy profiles, three-level model, Julia](profile_three_level_tidy_Julia.png)

![Tidy profiles, multivariate model, R](profile_multivariate_tidy_R.png)

![Tidy profiles, multivariate model, Python](profile_multivariate_tidy_Python.png)

![Tidy profiles, multivariate model, Julia](profile_multivariate_tidy_Julia.png)

## Results

The three-level model has a district variance of 0.0651 and a school variance of 0.0327 (R 5.3-4). The multivariate model has variances of 0.0261 (AL) and 0.0070 (PD) and a correlation of
0.6992. The tables after this set R, Python and Julia side by side; the curves themselves are compared through their grid, their estimate and maximum, their smallest, largest, first and last values and the sum of the log-likelihoods over the grid.

### Three-level model (districts and schools)

| Three-level model (districts and schools) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of effect sizes | 56 | 56 | 56 | 0 | ok |
| Overall mean | 0.184713 | 0.184713 | 0.184713 | 4.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 0.0845559 | 3.2e-11 | ok |
| District variance (sigma2, first) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| School variance (sigma2, second) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |

### Multivariate model (two outcomes per trial, ML)

| Multivariate model (two outcomes per trial, ML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of rows | 10 | 10 | 10 | 0 | ok |
| Mean, AL outcome | -0.337938 | -0.337938 | -0.337938 | 3.1e-12 | ok |
| Mean, PD outcome | 0.344839 | 0.344839 | 0.344839 | 1.7e-12 | ok |
| Variance tau2, AL | 0.0261445 | 0.0261445 | 0.0261445 | 3.0e-12 | ok |
| Variance tau2, PD | 0.007002 | 0.007002 | 0.007002 | 7.4e-13 | ok |
| Correlation rho | 0.69923 | 0.69923 | 0.69923 | 4.9e-11 | ok |
| Log-likelihood | 5.84066 | 5.84066 | 5.84066 | 1.8e-15 | ok |

### Confidence intervals and the cut-off line

The 95% limits of each component as reported by `confint`, and, for the components whose profile crosses the cut-off line inside the grid, the crossing found by interpolating the grid. The crossing is an approximation
(the grid has 20 points), so it differs a little from the interval; it is the same approximation in all three languages.

| Confidence limits from confint() (profile likelihood) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| District variance, estimate | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| District variance, lower limit | 0.0222328 | 0.0222328 | 0.0222328 | 2.4e-13 | ok |
| District variance, upper limit | 0.207242 | 0.207242 | 0.207242 | 4.6e-15 | ok |
| School variance, estimate | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| School variance, lower limit | 0.0162735 | 0.0162735 | 0.0162735 | 9.1e-14 | ok |
| School variance, upper limit | 0.0628255 | 0.0628255 | 0.0628255 | 1.5e-14 | ok |
| tau2, AL, estimate | 0.0261445 | 0.0261445 | 0.0261445 | 3.0e-12 | ok |
| tau2, AL, lower limit | 0.0082854 | 0.0082854 | 0.0082854 | 4.3e-15 | ok |
| tau2, AL, upper limit | 0.132306 | 0.132306 | 0.132306 | 1.2e-14 | ok |
| tau2, PD, estimate | 0.007002 | 0.007002 | 0.007002 | 7.4e-13 | ok |
| tau2, PD, lower limit | 0 | 0 | 0 | 0 | ok |
| tau2, PD, upper limit | 0.0635525 | 0.0635525 | 0.0635525 | 2.4e-16 | ok |
| rho, estimate | 0.69923 | 0.69923 | 0.69923 | 4.9e-11 | ok |
| rho, lower limit | -1 | -1 | -1 | 0 | ok |
| rho, upper limit | 1 | 1 | 1 | 0 | ok |

| Where the profile crosses the cut-off line (linear interpolation between grid points) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| District variance, lower crossing | 0.0236494 | 0.0236494 | 0.0236494 | 2.7e-12 | ok |
| District variance, upper crossing | 0.20726 | 0.20726 | 0.20726 | 1.9e-12 | ok |
| School variance, lower crossing | 0.0168017 | 0.0168017 | 0.0168017 | 6.5e-13 | ok |
| School variance, upper crossing | 0.0627849 | 0.0627849 | 0.0627849 | 7.6e-14 | ok |
| tau2, AL, lower crossing | 0.00912277 | 0.00912277 | 0.00912277 | 1.2e-14 | ok |
| tau2, PD, upper crossing | 0.0635585 | 0.0635585 | 0.0635585 | 1.4e-15 | ok |

### Profile curves

#### Profile: District variance (sigma2, first)

| Profile: District variance (sigma2, first) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 20 | 20 | 20 | 0 | ok |
| Grid points without a fit (NA) | 0 | 0 | 0 | 0 | ok |
| First value of the grid | 0.0162655 | 0.0162655 | 0.0162655 | 1.5e-11 | ok |
| Last value of the grid | 0.260248 | 0.260248 | 0.260248 | 2.5e-10 | ok |
| Estimate (vertical line) | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| Maximum log-likelihood (horizontal line) | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |
| Smallest profile log-likelihood | -10.9799 | -10.9799 | -10.9799 | 3.5e-09 | ok |
| Largest profile log-likelihood | -7.96123 | -7.96123 | -7.96123 | 1.2e-10 | ok |
| Profile log-likelihood at the first grid point | -10.9799 | -10.9799 | -10.9799 | 3.5e-09 | ok |
| Profile log-likelihood at the last grid point | -10.6046 | -10.6046 | -10.6046 | 3.2e-09 | ok |
| Sum of the profile log-likelihoods | -184.017 | -184.017 | -184.017 | 2.6e-08 | ok |

#### Profile: School variance (sigma2, second)

| Profile: School variance (sigma2, second) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 20 | 20 | 20 | 0 | ok |
| Grid points without a fit (NA) | 0 | 0 | 0 | 0 | ok |
| First value of the grid | 0.00818413 | 0.00818413 | 0.00818413 | 2.7e-12 | ok |
| Last value of the grid | 0.130946 | 0.130946 | 0.130946 | 4.3e-11 | ok |
| Estimate (vertical line) | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Maximum log-likelihood (horizontal line) | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |
| Smallest profile log-likelihood | -16.5278 | -16.5278 | -16.5278 | 3.9e-09 | ok |
| Largest profile log-likelihood | -7.96528 | -7.96528 | -7.96528 | 1.1e-10 | ok |
| Profile log-likelihood at the first grid point | -14.3356 | -14.3356 | -14.3356 | 2.4e-09 | ok |
| Profile log-likelihood at the last grid point | -16.5278 | -16.5278 | -16.5278 | 3.9e-09 | ok |
| Sum of the profile log-likelihoods | -232.448 | -232.448 | -232.448 | 3.3e-08 | ok |

#### Profile: Variance of the AL effects (tau2, first)

| Profile: Variance of the AL effects (tau2, first) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 20 | 20 | 20 | 0 | ok |
| Grid points without a fit (NA) | 0 | 0 | 0 | 0 | ok |
| First value of the grid | 0.00653613 | 0.00653613 | 0.00653613 | 7.6e-13 | ok |
| Last value of the grid | 0.104578 | 0.104578 | 0.104578 | 1.2e-11 | ok |
| Estimate (vertical line) | 0.0261445 | 0.0261445 | 0.0261445 | 3.0e-12 | ok |
| Maximum log-likelihood (horizontal line) | 5.84066 | 5.84066 | 5.84066 | 1.8e-15 | ok |
| Smallest profile log-likelihood | 2.86078 | 2.86078 | 2.86078 | 5.8e-10 | ok |
| Largest profile log-likelihood | 5.83905 | 5.83905 | 5.83905 | 9.6e-12 | ok |
| Profile log-likelihood at the first grid point | 2.86078 | 2.86078 | 2.86078 | 5.8e-10 | ok |
| Profile log-likelihood at the last grid point | 4.35947 | 4.35947 | 4.35947 | 2.1e-10 | ok |
| Sum of the profile log-likelihoods | 101.088 | 101.088 | 101.088 | 1.3e-09 | ok |

#### Profile: Variance of the PD effects (tau2, second)

| Profile: Variance of the PD effects (tau2, second) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 20 | 20 | 20 | 0 | ok |
| Grid points without a fit (NA) | 0 | 0 | 0 | 0 | ok |
| First value of the grid | 0.0017505 | 0.0017505 | 0.0017505 | 1.9e-13 | ok |
| Last value of the grid | 0.1 | 0.1 | 0.1 | 0 | ok |
| Estimate (vertical line) | 0.007002 | 0.007002 | 0.007002 | 7.4e-13 | ok |
| Maximum log-likelihood (horizontal line) | 5.84066 | 5.84066 | 5.84066 | 1.8e-15 | ok |
| Smallest profile log-likelihood | 3.07711 | 3.07711 | 3.07711 | 3.6e-15 | ok |
| Largest profile log-likelihood | 5.84062 | 5.84062 | 5.84062 | 1.7e-13 | ok |
| Profile log-likelihood at the first grid point | 5.48354 | 5.48354 | 5.48354 | 3.9e-11 | ok |
| Profile log-likelihood at the last grid point | 3.07711 | 3.07711 | 3.07711 | 3.6e-15 | ok |
| Sum of the profile log-likelihoods | 87.6935 | 87.6935 | 87.6935 | 1.1e-11 | ok |

#### Profile: Correlation of the random effects (rho)

| Profile: Correlation of the random effects (rho) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 20 | 20 | 20 | 0 | ok |
| Grid points without a fit (NA) | 0 | 0 | 0 | 0 | ok |
| First value of the grid | 0.19923 | 0.19923 | 0.19923 | 4.9e-11 | ok |
| Last value of the grid | 0.99999 | 0.99999 | 0.99999 | 0 | ok |
| Estimate (vertical line) | 0.69923 | 0.69923 | 0.69923 | 4.9e-11 | ok |
| Maximum log-likelihood (horizontal line) | 5.84066 | 5.84066 | 5.84066 | 1.8e-15 | ok |
| Smallest profile log-likelihood | 5.45933 | 5.45933 | 5.45933 | 6.4e-11 | ok |
| Largest profile log-likelihood | 5.84057 | 5.84057 | 5.84057 | 5.4e-13 | ok |
| Profile log-likelihood at the first grid point | 5.45933 | 5.45933 | 5.45933 | 6.4e-11 | ok |
| Profile log-likelihood at the last grid point | 5.56281 | 5.56281 | 5.56281 | 2.0e-12 | ok |
| Sum of the profile log-likelihoods | 114.134 | 114.134 | 114.134 | 3.3e-10 | ok |

#### Profile: Correlation over a chosen range (15 steps from -0.5 to 0.99)

| Profile: Correlation over a chosen range (15 steps from -0.5 to 0.99) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Grid points | 15 | 15 | 15 | 0 | ok |
| Grid points without a fit (NA) | 1 | 1 | 0 | 1.0e+00 | DIFFERENCE over 1e-6 |
| First value of the grid | -0.5 | -0.5 | -0.5 | 0 | ok |
| Last value of the grid | 0.99 | 0.99 | 0.99 | 0 | ok |
| Estimate (vertical line) | 0.69923 | 0.69923 | 0.69923 | 4.9e-11 | ok |
| Maximum log-likelihood (horizontal line) | 5.84066 | 5.84066 | 5.84066 | 1.8e-15 | ok |
| Smallest profile log-likelihood | 3.94604 | 3.94604 | 3.94604 | 5.3e-15 | ok |
| Largest profile log-likelihood | 5.83869 | 5.83869 | 5.83869 | 8.9e-15 | ok |
| Profile log-likelihood at the first grid point | 3.94604 | 3.94604 | 3.94604 | 5.3e-15 | ok |
| Profile log-likelihood at the last grid point | 5.57807 | 5.57807 | 5.57807 | 7.1e-15 | ok |


The corresponding limits from `confint` (0.0222 to 0.2072 for the district variance, 0.0163 to 0.0628 for the school variance) are
where the curves in the first figure cross the lower dotted line. For the multivariate model, `confint` gives 0.0083 to 0.1323 for the AL variance, 0.0000 to 0.0636 for the PD variance
and -1 to 1 for the correlation.

## Compared with R

The tables compare 99 quantities. The largest absolute difference from R in any of them is 1.0e+00; 1 quantities differ by more than 1e-6. The tolerance for the check column is 1e-6.
The quantities that differ are in these tables: Profile: Correlation over a chosen range (15 steps from -0.5 to 0.99). The cause is one grid point of the correlation profile over the chosen range: at a correlation of -0.39357 the model fit
did not give a value in R and in Python (the grid point is `NA`), while Julia fitted it and gave a log-likelihood of 4.0785, which lies between the values at its two neighbours on the grid (3.9460 at -0.5 and 4.5810 at -0.28714).
All other grid points, including the other 14 of this grid, agree. The row for the sum of the log-likelihoods is left out of that table for this reason. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

## What each language provides

Profiling several components in one call, `profile(res)` with no component named, works in R, Python and Julia, as does `profile(res, tau2 = 1)`, `profile(res, rho = 1)` and `confint` for the same components (checked by running each). An earlier
note of ours that said the plot of a profile with several components was missing in Python and Julia is out of date. What differs is how it is drawn, and these are differences of finish, found by looking at the figures:

- **Python.** `plot_profile` draws every component of a multi-component profile in one column of panels, R's default layout (`n2mfrow`); there is no option for one row, so the page gives the Python figures a taller canvas. Each panel has its own typeset title and axis label (sigma squared with a subscript, tau squared with a subscript, rho), the points are joined by a line as in R, and the space between panels is measured from the labels so that no title touches the axis label above it.
  A profile of a single `rma_mv` component can be drawn without `xlim` (an earlier build raised `KeyError: 'xlim'`); the page still passes `xlim` to match the R call.
- **Julia.** `plot_profile` also draws the panels in one column, without the connecting line, and the panel titles and axis labels of variance components appear as the raw expression text (for example `"Profile Plot for" ~ sigma[1]^2`) instead of typeset symbols; the correlation panel is typeset.
- **R.** `plot` on a profile of several components draws the panels in the layout set by `par(mfrow = ...)` (set to one row on this page), with typeset labels.

The numbers behind the plots are the same in all three languages, so the tidy figures above, drawn from the profile objects, are a way round these finishing differences until the package figures are improved.

## How to read it

- **District variance.** The profile peaks at 0.0651 and falls on both sides; the confidence interval is wide (0.022 to 0.207), and the curve is steeper on the left than on the right, so the data say more about how small
  the district variance can be than about how large it could be. The interval is not symmetric around the estimate, which is why profile intervals are preferred to estimate plus or minus 1.96 standard errors for variances.
- **School variance.** A tighter curve and interval (0.016 to 0.063): the 56 effect sizes within 11 districts say more about the variation among schools than the 11 districts say about the variation among districts.
- **Multivariate model.** The profile for the AL variance has a clear peak. The profile for the PD variance peaks near zero and its lower limit is zero: this variance is small and only bounded from above (0.064).
  The profile of the correlation is the flattest: over the whole grid from 0.2 to 1 the log-likelihood stays within 0.4 of the maximum, never reaching the cut-off, so the interval from `confint` is the full range -1 to 1.
  Five trials cannot tell how strongly the two random effects are correlated; the estimate of 0.6992 should not be given more weight than that.
- **A profile also checks the optimiser.** The vertical dotted line should sit at the top of the curve; if the curve has a higher point away from it, or the log-likelihood somewhere exceeds the maximum (a warning is given), the fitted model is not at the maximum.

Inspired by the plots section of the metafor project website (https://www.metafor-project.org/doku.php/plots) and its page on profile likelihood plots; see the original for the R version. The code, data choice and figures on this page were written for this project.
