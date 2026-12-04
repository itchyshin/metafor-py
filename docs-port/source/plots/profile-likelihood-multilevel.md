# Profile likelihood plots for multilevel models

```{raw} html
<p class="crumb"><a href="../plots.html">Plots</a> / Profile likelihood plots for multilevel models</p>
```

Checked against R <code>metafor</code> 5.3-4: 99 values, largest difference 3.1e-08. [Details](../r-check/plots/profile-likelihood-multilevel.md)

## Description

A profile likelihood plot shows how the log-likelihood of a model changes as one variance component is moved away from its estimate while everything else is re-estimated. The curve says how well
the data pin down that component: a sharp peak means the component is well determined, a flat or one-sided curve means it is not. The points where the curve falls below the maximum by half the
95% chi-square quantile (the cut-off line, 1.92 log-likelihood units) are the limits of the profile likelihood confidence interval, which is what `confint` reports for a variance component.

The single-component case is shown for a random-effects model (`rma`) on the page "Profile likelihood plots" and for the three-level model on the Konstantopoulos (2011) page. This page covers
what those pages do not: a model with **several** variance components profiled in one call, drawn as one figure with one panel per component, and a multivariate model where the components are variances
(`tau2`) and a correlation (`rho`) of an unstructured covariance matrix. The two models:

## Code

1. Fit the three-level model with `rma.mv`.
2. Call `profile` without naming a component: every variance component is profiled, and the result holds one profile per component. Draw them with `plot`, with `cline = TRUE` for the cut-off line.
3. Get the confidence interval of each component with `confint` and check that it is where the profile crosses the cut-off line.
4. Fit the multivariate model, profile its three components in one call, and draw them.
5. Profile one component alone (the correlation) over a chosen range with `xlim` and `steps`.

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

These snippets run on their own from a clone of the repository (see Getting started). In Python the plot function is `mf.plot_profile(profile_object)` (R calls `plot` on the profile object); it returns the recorded drawing, and the figure is a matplotlib figure.

## Figures

The dotted horizontal lines are the maximum and the cut-off of the 95% confidence interval; the dotted vertical line is the estimate.

![Profiles of the two variance components, Python (package output)](profile-likelihood-multilevel_files/profile_three_level_Python.png)

![Profiles of tau2 (twice) and rho, Python (package output)](profile-likelihood-multilevel_files/profile_multivariate_Python.png)

![Profile of rho over a chosen range, Python (package output)](profile-likelihood-multilevel_files/profile_rho_Python.png)

![Tidy profiles, three-level model, Python](profile-likelihood-multilevel_files/profile_three_level_tidy_Python.png)

![Tidy profiles, multivariate model, Python](profile-likelihood-multilevel_files/profile_multivariate_tidy_Python.png)

## Results

The multivariate model has variances of 0.0261 (AL) and 0.0070 (PD) and a correlation of 0.6992.

### Three-level model (districts and schools)

| Three-level model (districts and schools) | Python |
|---|---|
| Number of effect sizes | 56 |
| Overall mean | 0.184713 |
| Standard error | 0.0845559 |
| District variance (sigma2, first) | 0.0650619 |
| School variance (sigma2, second) | 0.0327365 |
| Log-likelihood | -7.95872 |

### Multivariate model (two outcomes per trial, ML)

| Multivariate model (two outcomes per trial, ML) | Python |
|---|---|
| Number of rows | 10 |
| Mean, AL outcome | -0.337938 |
| Mean, PD outcome | 0.344839 |
| Variance tau2, AL | 0.0261445 |
| Variance tau2, PD | 0.007002 |
| Correlation rho | 0.69923 |
| Log-likelihood | 5.84066 |

### Confidence intervals and the cut-off line

The 95% limits of each component as reported by `confint`, and, for the components whose profile crosses the cut-off line inside the grid, the crossing found by interpolating the grid. The crossing is an approximation
(the grid has 20 points), so it differs a little from the interval; it is the same approximation in both languages.

| Confidence limits from confint() (profile likelihood) | Python |
|---|---|
| District variance, estimate | 0.0650619 |
| District variance, lower limit | 0.0222328 |
| District variance, upper limit | 0.207242 |
| School variance, estimate | 0.0327365 |
| School variance, lower limit | 0.0162735 |
| School variance, upper limit | 0.0628255 |
| tau2, AL, estimate | 0.0261445 |
| tau2, AL, lower limit | 0.0082854 |
| tau2, AL, upper limit | 0.132306 |
| tau2, PD, estimate | 0.007002 |
| tau2, PD, lower limit | 0 |
| tau2, PD, upper limit | 0.0635525 |
| rho, estimate | 0.69923 |
| rho, lower limit | -1 |
| rho, upper limit | 1 |

| Where the profile crosses the cut-off line (linear interpolation between grid points) | Python |
|---|---|
| District variance, lower crossing | 0.0236494 |
| District variance, upper crossing | 0.20726 |
| School variance, lower crossing | 0.0168017 |
| School variance, upper crossing | 0.0627849 |
| tau2, AL, lower crossing | 0.00912277 |
| tau2, PD, upper crossing | 0.0635585 |

### Profile curves

#### Profile: District variance (sigma2, first)

| Profile: District variance (sigma2, first) | Python |
|---|---|
| Grid points | 20 |
| Grid points without a fit (NA) | 0 |
| First value of the grid | 0.0162655 |
| Last value of the grid | 0.260248 |
| Estimate (vertical line) | 0.0650619 |
| Maximum log-likelihood (horizontal line) | -7.95872 |
| Smallest profile log-likelihood | -10.9799 |
| Largest profile log-likelihood | -7.96123 |
| Profile log-likelihood at the first grid point | -10.9799 |
| Profile log-likelihood at the last grid point | -10.6046 |
| Sum of the profile log-likelihoods | -184.017 |

#### Profile: School variance (sigma2, second)

| Profile: School variance (sigma2, second) | Python |
|---|---|
| Grid points | 20 |
| Grid points without a fit (NA) | 0 |
| First value of the grid | 0.00818413 |
| Last value of the grid | 0.130946 |
| Estimate (vertical line) | 0.0327365 |
| Maximum log-likelihood (horizontal line) | -7.95872 |
| Smallest profile log-likelihood | -16.5278 |
| Largest profile log-likelihood | -7.96528 |
| Profile log-likelihood at the first grid point | -14.3356 |
| Profile log-likelihood at the last grid point | -16.5278 |
| Sum of the profile log-likelihoods | -232.448 |

#### Profile: Variance of the AL effects (tau2, first)

| Profile: Variance of the AL effects (tau2, first) | Python |
|---|---|
| Grid points | 20 |
| Grid points without a fit (NA) | 0 |
| First value of the grid | 0.00653613 |
| Last value of the grid | 0.104578 |
| Estimate (vertical line) | 0.0261445 |
| Maximum log-likelihood (horizontal line) | 5.84066 |
| Smallest profile log-likelihood | 2.86078 |
| Largest profile log-likelihood | 5.83905 |
| Profile log-likelihood at the first grid point | 2.86078 |
| Profile log-likelihood at the last grid point | 4.35947 |
| Sum of the profile log-likelihoods | 101.088 |

#### Profile: Variance of the PD effects (tau2, second)

| Profile: Variance of the PD effects (tau2, second) | Python |
|---|---|
| Grid points | 20 |
| Grid points without a fit (NA) | 0 |
| First value of the grid | 0.0017505 |
| Last value of the grid | 0.1 |
| Estimate (vertical line) | 0.007002 |
| Maximum log-likelihood (horizontal line) | 5.84066 |
| Smallest profile log-likelihood | 3.07711 |
| Largest profile log-likelihood | 5.84062 |
| Profile log-likelihood at the first grid point | 5.48354 |
| Profile log-likelihood at the last grid point | 3.07711 |
| Sum of the profile log-likelihoods | 87.6935 |

#### Profile: Correlation of the random effects (rho)

| Profile: Correlation of the random effects (rho) | Python |
|---|---|
| Grid points | 20 |
| Grid points without a fit (NA) | 0 |
| First value of the grid | 0.19923 |
| Last value of the grid | 0.99999 |
| Estimate (vertical line) | 0.69923 |
| Maximum log-likelihood (horizontal line) | 5.84066 |
| Smallest profile log-likelihood | 5.45933 |
| Largest profile log-likelihood | 5.84057 |
| Profile log-likelihood at the first grid point | 5.45933 |
| Profile log-likelihood at the last grid point | 5.56281 |
| Sum of the profile log-likelihoods | 114.134 |

#### Profile: Correlation over a chosen range (15 steps from -0.5 to 0.99)

| Profile: Correlation over a chosen range (15 steps from -0.5 to 0.99) | Python |
|---|---|
| Grid points | 15 |
| Grid points without a fit (NA) | 1 |
| First value of the grid | -0.5 |
| Last value of the grid | 0.99 |
| Estimate (vertical line) | 0.69923 |
| Maximum log-likelihood (horizontal line) | 5.84066 |
| Smallest profile log-likelihood | 3.94604 |
| Largest profile log-likelihood | 5.83869 |
| Profile log-likelihood at the first grid point | 3.94604 |
| Profile log-likelihood at the last grid point | 5.57807 |

The corresponding limits from `confint` (0.0222 to 0.2072 for the district variance, 0.0163 to 0.0628 for the school variance) are
where the curves in the first figure cross the lower dotted line. For the multivariate model, `confint` gives 0.0083 to 0.1323 for the AL variance, 0.0000 to 0.0636 for the PD variance
and -1 to 1 for the correlation.

## How to read this

The profile peaks at 0.0651 and falls on both sides; the confidence interval is wide (0.022 to 0.207), and the curve is steeper on the left than on the right, so the data say more about how small the district variance can be than about how large it could be. The interval is not symmetric around the estimate, which is why profile intervals are preferred to estimate plus or minus 1.96 standard errors for variances. A tighter curve and interval (0.016 to 0.063): the 56 effect sizes within 11 districts say more about the variation among schools than the 11 districts say about the variation among districts. The profile for the AL variance has a clear peak. The profile for the PD variance peaks near zero and its lower limit is zero: this variance is small and only bounded from above (0.064). The profile of the correlation is the flattest: over the whole grid from 0.2 to 1 the log-likelihood stays within 0.4 of the maximum, never reaching the cut-off, so the interval from `confint` is the full range -1 to 1.

## What each language provides

An earlier note of ours that said the plot of a profile with several components was missing in Python is out of date. What differs is how it is drawn, and these are differences of finish, found by looking at the figures:

- **Python.** `plot_profile` draws every component of a multi-component profile in one column of panels, R's default layout (`n2mfrow`); there is no option for one row, so the page gives the Python figures a taller canvas. Each panel has its own typeset title and axis label (sigma squared with a subscript, tau squared with a subscript, rho), the points are joined by a line as in R, and the space between panels is measured from the labels so that no title touches the axis label above it.
  A profile of a single `rma_mv` component can be drawn without `xlim` (an earlier build raised `KeyError: 'xlim'`); the page still passes `xlim` to match the R call.
- **R.** `plot` on a profile of several components draws the panels in the layout set by `par(mfrow = ...)` (set to one row on this page), with typeset labels.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```