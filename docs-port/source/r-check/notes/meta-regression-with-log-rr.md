# Numbers checked against R: Reading meta-regression coefficients when the outcome is a log risk ratio

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Reading meta-regression coefficients when the outcome is a log risk ratio</p>
```

This page is for readers who want to see how closely the numbers of [Reading meta-regression coefficients when the outcome is a log risk ratio](../../notes/meta-regression-with-log-rr.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Reading meta-regression coefficients when the outcome is a log risk ratio](../../notes/meta-regression-with-log-rr.md)

```{raw} html
<p class="count-line" data-n="95" data-big="4.0e-13" data-bad="0"><strong>Values listed on this page: 95</strong> (Python beside R, in the tables below). Largest difference 4.0e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Model 1: allocation method (log risk ratio scale)

| Model 1: allocation method (log risk ratio scale) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (alternate): estimate | -0.517956 | -0.517956 | 1.1e-16 | ok |
| Intercept (alternate): standard error | 0.441194 | 0.441194 | 3.9e-16 | ok |
| Intercept (alternate): p value | 0.2404 | 0.2404 | 7.8e-16 | ok |
| Intercept (alternate): CI lower | -1.38268 | -1.38268 | 2.2e-16 | ok |
| Intercept (alternate): CI upper | 0.346769 | 0.346769 | 3.9e-16 | ok |
| random: estimate | -0.447818 | -0.447818 | 5.6e-16 | ok |
| random: standard error | 0.515821 | 0.515821 | 1.1e-16 | ok |
| random: p value | 0.385304 | 0.385304 | 6.7e-16 | ok |
| random: CI lower | -1.45881 | -1.45881 | 4.4e-15 | ok |
| random: CI upper | 0.563173 | 0.563173 | 1.1e-16 | ok |
| systematic: estimate | 0.0890381 | 0.0890381 | 6.0e-16 | ok |
| systematic: standard error | 0.560035 | 0.560035 | 3.3e-16 | ok |
| systematic: p value | 0.873679 | 0.873679 | 7.8e-16 | ok |
| systematic: CI lower | -1.00861 | -1.00861 | 2.4e-15 | ok |
| systematic: CI upper | 1.18669 | 1.18669 | 8.9e-16 | ok |
| tau^2 (residual) | 0.361503 | 0.361503 | 2.2e-16 | ok |
| QM (test of moderators) | 1.76751 | 1.76751 | 2.9e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 2.8e-16 | ok |
| QE (residual heterogeneity) | 132.368 | 132.368 | 4.0e-13 | ok |
| R^2 (percent) | 0 | 0 | 0 | ok |

### Model 1: risk ratios and ratios of risk ratios

| Model 1: risk ratios and ratios of risk ratios | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Risk ratio, alternate: value | 0.595737 | 0.595737 | 2.2e-16 | ok |
| Risk ratio, alternate: CI lower | 0.250905 | 0.250905 | 5.6e-17 | ok |
| Risk ratio, alternate: CI upper | 1.41449 | 1.41449 | 3.1e-15 | ok |
| Risk ratio, random: value | 0.380688 | 0.380688 | 3.9e-16 | ok |
| Risk ratio, random: CI lower | 0.225471 | 0.225471 | 0 | ok |
| Risk ratio, random: CI upper | 0.642759 | 0.642759 | 2.2e-16 | ok |
| Risk ratio, systematic: value | 0.651214 | 0.651214 | 3.3e-16 | ok |
| Risk ratio, systematic: CI lower | 0.331212 | 0.331212 | 3.3e-16 | ok |
| Risk ratio, systematic: CI upper | 1.28039 | 1.28039 | 1.8e-15 | ok |
| Ratio, random against alternate: value | 0.639021 | 0.639021 | 5.6e-16 | ok |
| Ratio, random against alternate: CI lower | 0.232513 | 0.232513 | 1.7e-16 | ok |
| Ratio, random against alternate: CI upper | 1.75624 | 1.75624 | 8.9e-16 | ok |
| Ratio, systematic against random: value | 1.71062 | 1.71062 | 1.1e-15 | ok |
| Ratio, systematic against random: CI lower | 0.727323 | 0.727323 | 2.2e-16 | ok |
| Ratio, systematic against random: CI upper | 4.02328 | 4.02328 | 6.2e-15 | ok |

### Model 2: absolute latitude (log risk ratio scale)

| Model 2: absolute latitude (log risk ratio scale) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (equator): estimate | 0.251464 | 0.251464 | 1.2e-15 | ok |
| Intercept (equator): standard error | 0.249104 | 0.249104 | 2.8e-16 | ok |
| Intercept (equator): p value | 0.312746 | 0.312746 | 1.8e-15 | ok |
| Intercept (equator): CI lower | -0.23677 | -0.23677 | 1.2e-15 | ok |
| Intercept (equator): CI upper | 0.739699 | 0.739699 | 1.3e-15 | ok |
| Latitude (per degree): estimate | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Latitude (per degree): standard error | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| Latitude (per degree): p value | 5.24586e-05 | 5.24586e-05 | 2.6e-19 | ok |
| Latitude (per degree): CI lower | -0.0432047 | -0.0432047 | 1.4e-17 | ok |
| Latitude (per degree): CI upper | -0.0149986 | -0.0149986 | 2.1e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| QM (test of moderators) | 16.3571 | 16.3571 | 3.2e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 8.8e-20 | ok |
| QE (residual heterogeneity) | 30.7331 | 30.7331 | 1.7e-13 | ok |
| R^2 (percent) | 75.6245 | 75.6245 | 1.4e-14 | ok |

### Model 2: risk ratios at chosen latitudes

| Model 2: risk ratios at chosen latitudes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Risk ratio at 0 degrees: value | 1.28591 | 1.28591 | 1.3e-15 | ok |
| Risk ratio at 0 degrees: CI lower | 0.789173 | 0.789173 | 1.1e-15 | ok |
| Risk ratio at 0 degrees: CI upper | 2.0953 | 2.0953 | 5.8e-15 | ok |
| Risk ratio at 0 degrees: prediction interval lower | 0.620206 | 0.620206 | 1.1e-16 | ok |
| Risk ratio at 0 degrees: prediction interval upper | 2.66614 | 2.66614 | 5.3e-15 | ok |
| Risk ratio at 20 degrees: value | 0.718515 | 0.718515 | 1.1e-16 | ok |
| Risk ratio at 20 degrees: CI lower | 0.552573 | 0.552573 | 5.6e-16 | ok |
| Risk ratio at 20 degrees: CI upper | 0.93429 | 0.93429 | 1.1e-15 | ok |
| Risk ratio at 20 degrees: prediction interval lower | 0.393584 | 0.393584 | 5.6e-17 | ok |
| Risk ratio at 20 degrees: prediction interval upper | 1.3117 | 1.3117 | 1.8e-15 | ok |
| Risk ratio at 40 degrees: value | 0.401478 | 0.401478 | 1.1e-16 | ok |
| Risk ratio at 40 degrees: CI lower | 0.315119 | 0.315119 | 6.1e-16 | ok |
| Risk ratio at 40 degrees: CI upper | 0.511504 | 0.511504 | 2.2e-16 | ok |
| Risk ratio at 40 degrees: prediction interval lower | 0.221823 | 0.221823 | 4.2e-16 | ok |
| Risk ratio at 40 degrees: prediction interval upper | 0.726638 | 0.726638 | 6.7e-16 | ok |
| Risk ratio at 55 degrees: value | 0.259467 | 0.259467 | 1.7e-16 | ok |
| Risk ratio at 55 degrees: CI lower | 0.174945 | 0.174945 | 8.3e-17 | ok |
| Risk ratio at 55 degrees: CI upper | 0.384823 | 0.384823 | 0 | ok |
| Risk ratio at 55 degrees: prediction interval lower | 0.132794 | 0.132794 | 1.7e-16 | ok |
| Risk ratio at 55 degrees: prediction interval upper | 0.506973 | 0.506973 | 6.7e-16 | ok |

### Model 2: ratios of risk ratios for a difference in latitude

| Model 2: ratios of risk ratios for a difference in latitude | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Ratio for 10 degrees: value | 0.747503 | 0.747503 | 1.1e-16 | ok |
| Ratio for 10 degrees: CI lower | 0.649179 | 0.649179 | 0 | ok |
| Ratio for 10 degrees: CI upper | 0.86072 | 0.86072 | 2.2e-16 | ok |
| Ratio for 20 degrees: value | 0.558761 | 0.558761 | 2.2e-16 | ok |
| Ratio for 20 degrees: CI lower | 0.421433 | 0.421433 | 5.6e-17 | ok |
| Ratio for 20 degrees: CI upper | 0.740838 | 0.740838 | 3.3e-16 | ok |
| Risk ratio at 40 divided by risk ratio at 20 | 0.558761 | 0.558761 | ≤ 6.7e-16 | ok |
| exp(20 x slope), by hand | 0.558761 | 0.558761 | 2.2e-16 | ok |
| Risk ratio at 55 divided by risk ratio at 35, by hand | 0.558761 | 0.558761 | ≤ 6.7e-16 | ok |

### Model 3: latitude centred at 35 degrees

| Model 3: latitude centred at 35 degrees | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (35 degrees): estimate | -0.767094 | -0.767094 | 5.6e-16 | ok |
| Intercept (35 degrees): standard error | 0.109808 | 0.109808 | 3.6e-16 | ok |
| Intercept (35 degrees): p value | 2.83242e-12 | 2.83242e-12 | 4.0e-28 | ok |
| Intercept (35 degrees): CI lower | -0.982313 | -0.982313 | 1.1e-16 | ok |
| Intercept (35 degrees): CI upper | -0.551875 | -0.551875 | 1.1e-16 | ok |
| Latitude (per degree): estimate | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Latitude (per degree): standard error | 0.00719555 | 0.00719555 | 4.3e-18 | ok |
| Latitude (per degree): p value | 5.24586e-05 | 5.24586e-05 | 6.1e-20 | ok |
| Latitude (per degree): CI lower | -0.0432047 | -0.0432047 | 1.4e-17 | ok |
| Latitude (per degree): CI upper | -0.0149986 | -0.0149986 | 2.3e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| QM (test of moderators) | 16.3571 | 16.3571 | 3.9e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 2.8e-19 | ok |
| QE (residual heterogeneity) | 30.7331 | 30.7331 | 3.2e-14 | ok |
| R^2 (percent) | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Risk ratio at 35 degrees | 0.464361 | 0.464361 | 3.9e-16 | ok |
| Risk ratio at 35 degrees: CI lower | 0.374444 | 0.374444 | 2.8e-16 | ok |
| Risk ratio at 35 degrees: CI upper | 0.575869 | 0.575869 | 2.2e-16 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R regression plot](../../notes/meta-regression-with-log-rr_files/regplot_R.png)

## Summary of the check

*About the counts.* The tables on this page list 95 values. The text below may count saved quantities that are not all listed in a table (it names 97), so its numbers can differ from the 95 listed here.

The tables set the R 5.3-4 value beside the Python value for 97 quantities. The largest absolute difference from R is
4.0e-13; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Every value was produced by the scripts in this folder
(`logrr.R`, `logrr.py`) and written to `results_R.json` and `results_Python.json`. The two
figures were each drawn by `regplot` of the language concerned.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
