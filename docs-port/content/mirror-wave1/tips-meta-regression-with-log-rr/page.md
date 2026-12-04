# Reading meta-regression coefficients when the outcome is a log risk ratio

## Description

Risk ratios are analysed on the log scale, so every coefficient of a meta-regression model for risk ratios is a log risk ratio or a
difference between log risk ratios. Two rules turn them back into numbers that can be read directly:

- the exponential of a predicted value (intercept plus moderator terms) is a **risk ratio**;
- the exponential of a coefficient on its own, or of any difference between two predicted values, is a **ratio of two risk ratios**.

This page works through both rules with the 13 trials of the BCG vaccine against tuberculosis (`dat.bcg` from the metadat package). The log
risk ratio compares the vaccinated with the unvaccinated group, so a risk ratio below 1 means fewer cases among the vaccinated. Two
moderators are used, one at a time: the method of allocation (alternate, random or systematic) and the absolute latitude of the trial
site. All models are random-effects meta-regressions fitted by REML. A third model centres latitude so that the intercept has a
useful meaning.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor. The data come from the metadat package in R and from its Python and Julia companions.

## Steps

1. Compute the log risk ratio and its sampling variance from the 2 x 2 counts with `escalc`.
2. Fit the model with the allocation method. Use `predict` with `transf = exp` to get the risk ratio of each group.
3. Use `predict` with `intercept = FALSE` to get ratios of risk ratios between groups.
4. Fit the model with latitude. Predict the risk ratio at several latitudes, and the ratio of risk ratios for a 10 and a 20 degree difference.
5. Refit with latitude centred at 35 degrees and read the intercept as the risk ratio at 35 degrees.
6. Draw the fitted line on the risk ratio scale.

### R

```r
# Reading meta-regression coefficients when the outcome is a log risk ratio (13 BCG vaccine trials)
library(metafor)

dat <- dat.bcg   # from the metadat package: counts tpos, tneg, cpos, cneg, plus ablat (latitude) and alloc
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
# yi is the log risk ratio, vaccinated against unvaccinated: below 0 means fewer cases among the vaccinated

# Model 1: a categorical moderator (how the trial allocated people); the reference level is "alternate"
fit_alloc <- rma(yi, vi, mods = ~ alloc, data = dat)
fit_alloc

# Risk ratio in each allocation group: intercept plus the dummy codes, then exp()
rr_groups <- predict(fit_alloc, newmods = rbind(c(0, 0), c(1, 0), c(0, 1)), transf = exp)
rr_groups

# Ratio of two risk ratios: leave the intercept out and exponentiate a contrast of the coefficients
ratio_random_alt <- predict(fit_alloc, newmods = c(1, 0), intercept = FALSE, transf = exp)    # random against alternate
ratio_syst_random <- predict(fit_alloc, newmods = c(-1, 1), intercept = FALSE, transf = exp)  # systematic against random

# Model 2: a continuous moderator (absolute latitude of the trial site, in degrees)
fit_lat <- rma(yi, vi, mods = ~ ablat, data = dat)
fit_lat

# Risk ratio at chosen latitudes (0 is the equator, far outside the observed range of 13 to 55 degrees)
rr_lat <- predict(fit_lat, newmods = c(0, 20, 40, 55), transf = exp)
rr_lat

# Ratio of risk ratios for a difference in latitude: only the difference matters
ratio_10 <- predict(fit_lat, newmods = 10, intercept = FALSE, transf = exp)   # 10 degrees further from the equator
ratio_20 <- predict(fit_lat, newmods = 20, intercept = FALSE, transf = exp)   # 20 degrees, for example 40 against 20

# Model 3: the same model with latitude centred at 35 degrees, so that the intercept is inside the data
dat$ablat35 <- dat$ablat - 35
fit_c35 <- rma(yi, vi, mods = ~ ablat35, data = dat)
rr_at_35 <- predict(fit_c35, newmods = 0, transf = exp)

# Figure: the fitted line on the risk ratio scale
png("regplot_R.png", width = 7, height = 5.5, units = "in", res = 150)
regplot(fit_lat, mod = "ablat", transf = exp, refline = 1, xlab = "Absolute latitude (degrees)", ylab = "Risk ratio")
dev.off()
```

### Python

```python
# Reading meta-regression coefficients when the outcome is a log risk ratio (13 BCG vaccine trials)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render

dat = metadat.load("dat.bcg", as_frame=True)   # counts tpos, tneg, cpos, cneg, plus ablat (latitude) and alloc
es = mf.escalc("RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"])
dat["yi"] = np.asarray(es["yi"]); dat["vi"] = np.asarray(es["vi"])
# yi is the log risk ratio, vaccinated against unvaccinated: below 0 means fewer cases among the vaccinated

# Model 1: a categorical moderator (how the trial allocated people); the reference level is "alternate"
fit_alloc = mf.rma("yi", "vi", mods="~ alloc", data=dat)
print(fit_alloc)

# Risk ratio in each allocation group: intercept plus the dummy codes, then exp()
rr_groups = mf.predict(fit_alloc, newmods=[[0, 0], [1, 0], [0, 1]], transf=np.exp)
print(rr_groups)

# Ratio of two risk ratios: leave the intercept out and exponentiate a contrast of the coefficients
ratio_random_alt = mf.predict(fit_alloc, newmods=[1, 0], intercept=False, transf=np.exp)    # random against alternate
ratio_syst_random = mf.predict(fit_alloc, newmods=[-1, 1], intercept=False, transf=np.exp)  # systematic against random

# Model 2: a continuous moderator (absolute latitude of the trial site, in degrees)
fit_lat = mf.rma("yi", "vi", mods="~ ablat", data=dat)
print(fit_lat)

# Risk ratio at chosen latitudes (0 is the equator, far outside the observed range of 13 to 55 degrees)
rr_lat = mf.predict(fit_lat, newmods=[0, 20, 40, 55], transf=np.exp)
print(rr_lat)

# Ratio of risk ratios for a difference in latitude: only the difference matters
ratio_10 = mf.predict(fit_lat, newmods=10, intercept=False, transf=np.exp)   # 10 degrees further from the equator
ratio_20 = mf.predict(fit_lat, newmods=20, intercept=False, transf=np.exp)   # 20 degrees, for example 40 against 20

# Model 3: the same model with latitude centred at 35 degrees, so that the intercept is inside the data
dat["ablat35"] = dat["ablat"] - 35
fit_c35 = mf.rma("yi", "vi", mods="~ ablat35", data=dat)
rr_at_35 = mf.predict(fit_c35, newmods=0, transf=np.exp)

# Figure: the fitted line on the risk ratio scale
r = mf.regplot(fit_lat, mod="ablat", transf=np.exp, refline=1, xlab="Absolute latitude (degrees)", ylab="Risk ratio", draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("regplot_Python.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# Reading meta-regression coefficients when the outcome is a log risk ratio (13 BCG vaccine trials)
using Metafor, Metadat, CairoMakie   # CairoMakie draws the figure
using Metafor: render_trace

dat = Metadat.dat_bcg()   # counts tpos, tneg, cpos, cneg, plus ablat (latitude) and alloc
es = escalc("RR"; ai = dat.tpos, bi = dat.tneg, ci = dat.cpos, di = dat.cneg)
dat = merge(dat, (yi = es.yi, vi = es.vi, ablat35 = dat.ablat .- 35))
# yi is the log risk ratio, vaccinated against unvaccinated: below 0 means fewer cases among the vaccinated

# Model 1: a categorical moderator (how the trial allocated people); the reference level is "alternate"
fit_alloc = rma(dat.yi, dat.vi; mods = "~ alloc", data = dat)
println(fit_alloc)

# Risk ratio in each allocation group: intercept plus the dummy codes, then exp()
rr_groups = predict(fit_alloc; newmods = [0 0; 1 0; 0 1], transf = exp)
println(rr_groups)

# Ratio of two risk ratios: leave the intercept out and exponentiate a contrast of the coefficients
ratio_random_alt = predict(fit_alloc; newmods = [1 0], intercept = false, transf = exp)    # random against alternate
ratio_syst_random = predict(fit_alloc; newmods = [-1 1], intercept = false, transf = exp)  # systematic against random

# Model 2: a continuous moderator (absolute latitude of the trial site, in degrees)
fit_lat = rma(dat.yi, dat.vi; mods = "~ ablat", data = dat)
println(fit_lat)

# Risk ratio at chosen latitudes (0 is the equator, far outside the observed range of 13 to 55 degrees)
rr_lat = predict(fit_lat; newmods = [0, 20, 40, 55], transf = exp)
println(rr_lat)

# Ratio of risk ratios for a difference in latitude: only the difference matters
ratio_10 = predict(fit_lat; newmods = 10, intercept = false, transf = exp)   # 10 degrees further from the equator
ratio_20 = predict(fit_lat; newmods = 20, intercept = false, transf = exp)   # 20 degrees, for example 40 against 20

# Model 3: the same model with latitude centred at 35 degrees, so that the intercept is inside the data
fit_c35 = rma(dat.yi, dat.vi; mods = "~ ablat35", data = dat)
rr_at_35 = predict(fit_c35; newmods = 0, transf = exp)

# Figure: the fitted line on the risk ratio scale
r = regplot(fit_lat; mod = "ablat", transf = exp, refline = 1, xlab = "Absolute latitude (degrees)", ylab = "Risk ratio", draw = false)
render_trace(r.trace; file = "regplot_Julia.png", size = (700, 550))
```

## Results

### Figure: fitted line on the risk ratio scale

| R | Python | Julia |
|---|---|---|
| ![R regression plot](regplot_R.png) | ![Python regression plot](regplot_Python.png) | ![Julia regression plot](regplot_Julia.png) |

Each point is a trial, drawn larger when the trial has more weight. The line is the predicted risk ratio and the band its 95% confidence
interval. A straight line on the log scale becomes a curve after `exp`.

### Model 1: allocation method (log risk ratio scale)

| Model 1: allocation method (log risk ratio scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (alternate): estimate | -0.517956 | -0.517956 | -0.517956 | 2.7e-15 | ok |
| Intercept (alternate): standard error | 0.441194 | 0.441194 | 0.441194 | 3.9e-16 | ok |
| Intercept (alternate): p value | 0.2404 | 0.2404 | 0.2404 | 2.9e-15 | ok |
| Intercept (alternate): CI lower | -1.38268 | -1.38268 | -1.38268 | 6.7e-16 | ok |
| Intercept (alternate): CI upper | 0.346769 | 0.346769 | 0.346769 | 4.7e-15 | ok |
| random: estimate | -0.447818 | -0.447818 | -0.447818 | 2.5e-15 | ok |
| random: standard error | 0.515821 | 0.515821 | 0.515821 | 2.2e-16 | ok |
| random: p value | 0.385304 | 0.385304 | 0.385304 | 2.6e-15 | ok |
| random: CI lower | -1.45881 | -1.45881 | -1.45881 | 9.1e-15 | ok |
| random: CI upper | 0.563173 | 0.563173 | 0.563173 | 8.9e-16 | ok |
| systematic: estimate | 0.0890381 | 0.0890381 | 0.0890381 | 2.9e-15 | ok |
| systematic: standard error | 0.560035 | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic: p value | 0.873679 | 0.873679 | 0.873679 | 4.0e-15 | ok |
| systematic: CI lower | -1.00861 | -1.00861 | -1.00861 | 2.7e-15 | ok |
| systematic: CI upper | 1.18669 | 1.18669 | 1.18669 | 1.1e-15 | ok |
| tau^2 (residual) | 0.361503 | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QM (test of moderators) | 1.76751 | 1.76751 | 1.76751 | 4.7e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 0.413228 | 2.8e-16 | ok |
| QE (residual heterogeneity) | 132.368 | 132.368 | 132.368 | 4.0e-13 | ok |
| R^2 (percent) | 0 | 0 | 0 | 0 | ok |

### Model 1: risk ratios and ratios of risk ratios

| Model 1: risk ratios and ratios of risk ratios | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Risk ratio, alternate: value | 0.595737 | 0.595737 | 0.595737 | 1.3e-15 | ok |
| Risk ratio, alternate: CI lower | 0.250905 | 0.250905 | 0.250905 | 2.8e-16 | ok |
| Risk ratio, alternate: CI upper | 1.41449 | 1.41449 | 1.41449 | 3.1e-15 | ok |
| Risk ratio, random: value | 0.380688 | 0.380688 | 0.380688 | 3.9e-16 | ok |
| Risk ratio, random: CI lower | 0.225471 | 0.225471 | 0.225471 | 8.3e-17 | ok |
| Risk ratio, random: CI upper | 0.642759 | 0.642759 | 0.642759 | 8.9e-16 | ok |
| Risk ratio, systematic: value | 0.651214 | 0.651214 | 0.651214 | 3.3e-16 | ok |
| Risk ratio, systematic: CI lower | 0.331212 | 0.331212 | 0.331212 | 8.9e-16 | ok |
| Risk ratio, systematic: CI upper | 1.28039 | 1.28039 | 1.28039 | 1.8e-15 | ok |
| Ratio, random against alternate: value | 0.639021 | 0.639021 | 0.639021 | 1.8e-15 | ok |
| Ratio, random against alternate: CI lower | 0.232513 | 0.232513 | 0.232513 | 1.2e-15 | ok |
| Ratio, random against alternate: CI upper | 1.75624 | 1.75624 | 1.75624 | 8.9e-16 | ok |
| Ratio, systematic against random: value | 1.71062 | 1.71062 | 1.71062 | 1.1e-15 | ok |
| Ratio, systematic against random: CI lower | 0.727323 | 0.727323 | 0.727323 | 2.1e-15 | ok |
| Ratio, systematic against random: CI upper | 4.02328 | 4.02328 | 4.02328 | 6.2e-15 | ok |

### Model 2: absolute latitude (log risk ratio scale)

| Model 2: absolute latitude (log risk ratio scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (equator): estimate | 0.251464 | 0.251464 | 0.251464 | 3.2e-15 | ok |
| Intercept (equator): standard error | 0.249104 | 0.249104 | 0.249104 | 3.3e-16 | ok |
| Intercept (equator): p value | 0.312746 | 0.312746 | 0.312746 | 5.7e-15 | ok |
| Intercept (equator): CI lower | -0.23677 | -0.23677 | -0.23677 | 2.1e-15 | ok |
| Intercept (equator): CI upper | 0.739699 | 0.739699 | 0.739699 | 4.2e-15 | ok |
| Latitude (per degree): estimate | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| Latitude (per degree): standard error | 0.00719555 | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| Latitude (per degree): p value | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.7e-18 | ok |
| Latitude (per degree): CI lower | -0.0432047 | -0.0432047 | -0.0432047 | 9.7e-17 | ok |
| Latitude (per degree): CI upper | -0.0149986 | -0.0149986 | -0.0149986 | 2.3e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| QM (test of moderators) | 16.3571 | 16.3571 | 16.3571 | 5.3e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.4e-18 | ok |
| QE (residual heterogeneity) | 30.7331 | 30.7331 | 30.7331 | 1.7e-13 | ok |
| R^2 (percent) | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |

### Model 2: risk ratios at chosen latitudes

| Model 2: risk ratios at chosen latitudes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Risk ratio at 0 degrees: value | 1.28591 | 1.28591 | 1.28591 | 3.8e-15 | ok |
| Risk ratio at 0 degrees: CI lower | 0.789173 | 0.789173 | 0.789173 | 1.8e-15 | ok |
| Risk ratio at 0 degrees: CI upper | 2.0953 | 2.0953 | 2.0953 | 1.2e-14 | ok |
| Risk ratio at 0 degrees: prediction interval lower | 0.620206 | 0.620206 | 0.620206 | 1.1e-16 | ok |
| Risk ratio at 0 degrees: prediction interval upper | 2.66614 | 2.66614 | 2.66614 | 1.5e-14 | ok |
| Risk ratio at 20 degrees: value | 0.718515 | 0.718515 | 0.718515 | 3.3e-16 | ok |
| Risk ratio at 20 degrees: CI lower | 0.552573 | 0.552573 | 0.552573 | 5.6e-16 | ok |
| Risk ratio at 20 degrees: CI upper | 0.93429 | 0.93429 | 0.93429 | 1.9e-15 | ok |
| Risk ratio at 20 degrees: prediction interval lower | 0.393584 | 0.393584 | 0.393584 | 3.9e-16 | ok |
| Risk ratio at 20 degrees: prediction interval upper | 1.3117 | 1.3117 | 1.3117 | 1.8e-15 | ok |
| Risk ratio at 40 degrees: value | 0.401478 | 0.401478 | 0.401478 | 4.4e-16 | ok |
| Risk ratio at 40 degrees: CI lower | 0.315119 | 0.315119 | 0.315119 | 6.1e-16 | ok |
| Risk ratio at 40 degrees: CI upper | 0.511504 | 0.511504 | 0.511504 | 2.2e-16 | ok |
| Risk ratio at 40 degrees: prediction interval lower | 0.221823 | 0.221823 | 0.221823 | 4.2e-16 | ok |
| Risk ratio at 40 degrees: prediction interval upper | 0.726638 | 0.726638 | 0.726638 | 8.9e-16 | ok |
| Risk ratio at 55 degrees: value | 0.259467 | 0.259467 | 0.259467 | 5.0e-16 | ok |
| Risk ratio at 55 degrees: CI lower | 0.174945 | 0.174945 | 0.174945 | 6.9e-16 | ok |
| Risk ratio at 55 degrees: CI upper | 0.384823 | 0.384823 | 0.384823 | 5.0e-16 | ok |
| Risk ratio at 55 degrees: prediction interval lower | 0.132794 | 0.132794 | 0.132794 | 7.5e-16 | ok |
| Risk ratio at 55 degrees: prediction interval upper | 0.506973 | 0.506973 | 0.506973 | 6.7e-16 | ok |

### Model 2: ratios of risk ratios for a difference in latitude

| Model 2: ratios of risk ratios for a difference in latitude | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Ratio for 10 degrees: value | 0.747503 | 0.747503 | 0.747503 | 6.7e-16 | ok |
| Ratio for 10 degrees: CI lower | 0.649179 | 0.649179 | 0.649179 | 6.7e-16 | ok |
| Ratio for 10 degrees: CI upper | 0.86072 | 0.86072 | 0.86072 | 2.2e-16 | ok |
| Ratio for 20 degrees: value | 0.558761 | 0.558761 | 0.558761 | 5.6e-16 | ok |
| Ratio for 20 degrees: CI lower | 0.421433 | 0.421433 | 0.421433 | 9.4e-16 | ok |
| Ratio for 20 degrees: CI upper | 0.740838 | 0.740838 | 0.740838 | 1.0e-15 | ok |
| Risk ratio at 40 divided by risk ratio at 20 | 0.558761 | 0.558761 | 0.558761 | 6.7e-16 | ok |
| exp(20 x slope), by hand | 0.558761 | 0.558761 | 0.558761 | 5.6e-16 | ok |
| Risk ratio at 55 divided by risk ratio at 35, by hand | 0.558761 | 0.558761 | 0.558761 | 6.7e-16 | ok |

### Model 3: latitude centred at 35 degrees

| Model 3: latitude centred at 35 degrees | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (35 degrees): estimate | -0.767094 | -0.767094 | -0.767094 | 5.6e-16 | ok |
| Intercept (35 degrees): standard error | 0.109808 | 0.109808 | 0.109808 | 3.6e-16 | ok |
| Intercept (35 degrees): p value | 2.83242e-12 | 2.83242e-12 | 2.83242e-12 | 4.5e-26 | ok |
| Intercept (35 degrees): CI lower | -0.982313 | -0.982313 | -0.982313 | 6.7e-16 | ok |
| Intercept (35 degrees): CI upper | -0.551875 | -0.551875 | -0.551875 | 4.4e-16 | ok |
| Latitude (per degree): estimate | -0.0291017 | -0.0291017 | -0.0291017 | 4.5e-17 | ok |
| Latitude (per degree): standard error | 0.00719555 | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| Latitude (per degree): p value | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 5.0e-19 | ok |
| Latitude (per degree): CI lower | -0.0432047 | -0.0432047 | -0.0432047 | 2.8e-17 | ok |
| Latitude (per degree): CI upper | -0.0149986 | -0.0149986 | -0.0149986 | 4.5e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 0.0763547 | 5.6e-17 | ok |
| QM (test of moderators) | 16.3571 | 16.3571 | 16.3571 | 3.9e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.8e-19 | ok |
| QE (residual heterogeneity) | 30.7331 | 30.7331 | 30.7331 | 3.9e-14 | ok |
| R^2 (percent) | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Risk ratio at 35 degrees | 0.464361 | 0.464361 | 0.464361 | 4.4e-16 | ok |
| Risk ratio at 35 degrees: CI lower | 0.374444 | 0.374444 | 0.374444 | 2.8e-16 | ok |
| Risk ratio at 35 degrees: CI upper | 0.575869 | 0.575869 | 0.575869 | 4.4e-16 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 97 quantities. The largest absolute difference from R is
4.0e-13; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Every value was produced by the scripts in this folder
(`logrr.R`, `logrr.py`, `logrr.jl`) and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The three
figures were each drawn by `regplot` of the language concerned.

## How to read it

**A categorical moderator.**

- The intercept (-0.5180) is the average log risk ratio in the reference group, trials with alternate allocation. Its exponential,
  0.60 (95% CI 0.25 to 1.41), is the risk ratio in that group.
- The coefficient for random allocation (-0.4478) is not a log risk ratio. It is the difference between the average log risk
  ratio of the random-allocation trials and that of the reference group. To get the risk ratio under random allocation, add it to the
  intercept and then exponentiate: 0.38 (95% CI 0.23 to 0.64).
- The exponential of that coefficient alone, 0.64 (95% CI 0.23 to 1.76), is a ratio of two risk ratios: the risk ratio under random
  allocation divided by the one under alternate allocation (0.3807 / 0.5957). A value of 1 would mean the
  same vaccine effect in both groups.
- Any other pair is compared through a contrast. Systematic against random allocation uses the weights -1 and 1 on the two
  coefficients and gives 1.71 (95% CI 0.73 to 4.02).
- Here the intervals of both ratios include 1 and the test of the moderator is not significant (QM = 1.77, 2 df,
  p = 0.41), so these data give no evidence that the vaccine effect depends on the allocation method. The steps are shown for the reading, not for the finding.

**A continuous moderator.**

- The intercept (0.2515) is the predicted log risk ratio when latitude is 0, the equator: a risk ratio of 1.29 (95% CI 0.79 to 2.10). The trials
  lie between 13 and 55 degrees, so this is an extrapolation far outside the data and should not be reported as a finding.
- The slope (-0.0291) is the change in the log risk ratio for each degree further from the equator. Its exponential is the factor by
  which the risk ratio is multiplied per degree. Per degree the factor is close to 1, so a larger step is easier to read: for 10
  degrees the factor is 0.75 (95% CI 0.65 to 0.86), that is, the risk ratio falls by about 25 percent for every 10 degrees.
- The predicted risk ratio is 0.72 at 20 degrees and 0.40 at 40 degrees. Their quotient,
  0.5588, equals the exponential of 20 times the slope, 0.5588 (95% CI 0.4214 to 0.7408).
- Only the difference in latitude matters for such a ratio. Going from 35 to 55 degrees gives the same factor (0.5588),
  although the two risk ratios involved are different.
- The model is multiplicative on the risk ratio scale: equal steps in latitude multiply the risk ratio by the same factor. They do not subtract the same amount.

**Centring.**

- Subtracting 35 from latitude leaves the slope unchanged (-0.0291) and moves the intercept to -0.7671,
  the log risk ratio at 35 degrees. Its exponential, 0.46 (95% CI 0.37 to 0.58), is a statement about a latitude inside the data. The
  heterogeneity estimates and the test of the moderator are the same as in model 2.

**Confidence and prediction intervals.**

- `predict` transforms the interval bounds with the same function, so the intervals are not symmetric around the estimate on the risk ratio scale.
- For a predicted risk ratio the prediction interval describes where the true risk ratio of a single new trial at that latitude is
  expected to lie. With `intercept = FALSE` the result is a ratio of risk ratios, and only its confidence interval is used on this page.

**Other measures.** The same reading holds for every outcome analysed on the log scale: log odds ratios, log incidence rate ratios,
log hazard ratios and log response ratios. Exponentiated predictions are odds ratios (and so on), and exponentiated coefficients are ratios of them.

Inspired by the tip "Interpreting Coefficients in Meta-Regression Models with (Log) Risk Ratios" on the metafor project website
(https://www.metafor-project.org/doku.php/tips:meta_regression_with_log_rr); see the original for the R version.
