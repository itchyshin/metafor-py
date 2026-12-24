# Random-effects meta-regression of the BCG vaccine trials

## Description

The BCG vaccine is used to prevent tuberculosis. Thirteen trials compared vaccinated and unvaccinated groups, and the log risk
ratio of tuberculosis differs a lot between them (the Q test is far beyond chance). One candidate explanation is the absolute latitude of
the trial site, which stands in for how common other mycobacteria are. This page walks through a random-effects meta-regression of the
log risk ratio on latitude, using the empirical Bayes (EB) estimator of the between-trial variance, and compares it with the same
regression under a fixed-effects assumption. Berkey, Hoaglin, Mosteller and Colditz (1995) proposed a random-effects regression model for meta-analysis and used trials of this kind as an example; this page is an independent worked example written for this project.

The data are the `dat.bcg` data set of the metadat package (13 trials; the companion packages for Python and Julia carry the same data).
The columns used are the counts of tuberculosis cases and non-cases in the vaccinated and control groups (`tpos`, `tneg`, `cpos`, `cneg`)
and the absolute latitude `ablat`. The first rows show the structure:

| trial | author | year | tpos | tneg | cpos | cneg | ablat |
|---|---|---|---|---|---|---|---|
| 1 | Aronson | 1948 | 4 | 119 | 11 | 128 | 44 |
| 2 | Ferguson & Simes | 1949 | 6 | 300 | 29 | 274 | 55 |
| 3 | Rosenthal et al | 1960 | 3 | 228 | 11 | 209 | 42 |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and turn each 2 x 2 table into a log risk ratio and its sampling variance with `escalc` (`measure = "RR"`).
2. Fit an intercept-only random-effects model with `method = "EB"`.
3. Add latitude as a moderator, again with EB, and fit the same regression with `method = "FE"`.
4. Test the latitude coefficient with `anova` (coefficient 2; the intercept is coefficient 1).
5. Use `predict` with `newmods` to get the risk ratio expected at latitudes 15, 35 and 55 degrees, back-transformed with `exp`.
6. Draw the regression with `regplot`, then compare the three languages.

### R

```r
# Random-effects meta-regression of the BCG vaccine trials with the empirical Bayes estimator
library(metafor)
library(metadat)

# Log risk ratios for the 13 trials
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Intercept-only random-effects model, empirical Bayes estimate of tau^2
res0 <- rma(yi, vi, data = dat, method = "EB")

# Add absolute latitude as a moderator (EB again), and fit the same model with fixed effects
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "EB")
res_fe <- rma(yi, vi, mods = ~ ablat, data = dat, method = "FE")

# Wald-type test of the moderator
an <- anova(res1, btt = 2)

# Predicted risk ratio (back-transformed) at three latitudes
pr <- predict(res1, newmods = c(15, 35, 55), transf = exp)
```

### Python

```python
# Random-effects meta-regression of the BCG vaccine trials with the empirical Bayes estimator
import numpy as np
import pandas as pd
import metadat
import metafor as mf

d = pd.DataFrame(metadat.load("dat.bcg"))

# Log risk ratios for the 13 trials
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)

# Intercept-only random-effects model, empirical Bayes estimate of tau^2
res0 = mf.rma(dat["yi"], dat["vi"], method="EB")

# Add absolute latitude as a moderator (EB again), and fit the same model with fixed effects
res1 = mf.rma(dat["yi"], dat["vi"], mods=np.asarray(d["ablat"], dtype=float), method="EB")
res_fe = mf.rma(dat["yi"], dat["vi"], mods=np.asarray(d["ablat"], dtype=float), method="FE")

# Wald-type test of the moderator (coefficient 2; the intercept is coefficient 1)
an = mf.anova(res1, btt=2)

# Predicted risk ratio (back-transformed) at three latitudes
pr = mf.predict(res1, newmods=[15, 35, 55], transf=np.exp)
```

### Julia

```julia
# Random-effects meta-regression of the BCG vaccine trials with the empirical Bayes estimator
using Metafor, Metadat

d = Metadat.dat_bcg()

# Log risk ratios for the 13 trials
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)

# Intercept-only random-effects model, empirical Bayes estimate of tau^2
res0 = rma(dat.yi, dat.vi; method = "EB")

# Add absolute latitude as a moderator (EB again), and fit the same model with fixed effects
res1 = rma(dat.yi, dat.vi; mods = Float64.(d.ablat), method = "EB")
res_fe = rma(dat.yi, dat.vi; mods = Float64.(d.ablat), method = "FE")

# Wald-type test of the moderator (coefficient 2; the intercept is coefficient 1)
an = anova(res1; btt = 2)

# Predicted risk ratio (back-transformed) at three latitudes
pr = predict(res1; newmods = [15.0, 35.0, 55.0], transf = exp)
```

The scripts that produced the saved results (`berkey1995.R`, `berkey1995.py`, `berkey1995.jl`) run these snippets and additionally write the
numbers to `results_*.json`.

## Results

The summary shows R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Intercept-only model: pooled risk ratio (exp of the estimate) | 0.489 |
| Intercept-only model: tau2 (EB), I2 | 0.3181, 92.3 percent |
| With latitude: slope per degree of latitude (log risk ratio) | -0.0286 (standard error 0.0091) |
| With latitude: residual tau2 (EB), R2 | 0.1421, 55.3 percent |
| Test of the latitude coefficient | QM = 9.918, p = 0.0016 |
| Predicted risk ratio at latitude 15, 35, 55 | 0.813, 0.459, 0.259 |

### Intercept only (EB)

| Intercept only (EB) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept: estimate | -0.714968 | -0.714968 | -0.714968 | 5.6e-16 | ok |
| Intercept: standard error | 0.180892 | 0.180892 | 0.180892 | 4.7e-16 | ok |
| Intercept: z value | -3.95245 | -3.95245 | -3.95245 | 1.3e-15 | ok |
| Intercept: p value | 7.73537e-05 | 7.73537e-05 | 7.73537e-05 | 2.6e-19 | ok |
| Intercept: ci lower | -1.06951 | -1.06951 | -1.06951 | 4.0e-15 | ok |
| Intercept: ci upper | -0.360426 | -0.360426 | -0.360426 | 1.1e-15 | ok |
| tau2 (between-trial variance) | 0.318069 | 0.318069 | 0.318069 | 5.6e-17 | ok |
| I2 (percent) | 92.3303 | 92.3303 | 92.3303 | 4.3e-14 | ok |
| H2 | 13.0384 | 13.0384 | 13.0384 | 2.1e-14 | ok |
| QE (Q for residual heterogeneity) | 152.233 | 152.233 | 152.233 | 2.8e-13 | ok |
| p value of QE | 1.99676e-26 | 1.99676e-26 | 1.99676e-26 | 2.5e-40 | ok |

### EB with latitude

| EB with latitude | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept: estimate | 0.221915 | 0.221915 | 0.221915 | 1.6e-15 | ok |
| Intercept: standard error | 0.317476 | 0.317476 | 0.317476 | 3.9e-16 | ok |
| Intercept: z value | 0.698998 | 0.698998 | 0.698998 | 4.0e-15 | ok |
| Intercept: p value | 0.484553 | 0.484553 | 0.484553 | 2.3e-15 | ok |
| Intercept: ci lower | -0.400326 | -0.400326 | -0.400326 | 2.9e-15 | ok |
| Intercept: ci upper | 0.844156 | 0.844156 | 0.844156 | 8.9e-16 | ok |
| Latitude: estimate | -0.0285645 | -0.0285645 | -0.0285645 | 5.2e-17 | ok |
| Latitude: standard error | 0.00907025 | 0.00907025 | 0.00907025 | 8.7e-18 | ok |
| Latitude: z value | -3.14925 | -3.14925 | -3.14925 | 4.4e-15 | ok |
| Latitude: p value | 0.00163688 | 0.00163688 | 0.00163688 | 3.1e-17 | ok |
| Latitude: ci lower | -0.0463419 | -0.0463419 | -0.0463419 | 2.1e-17 | ok |
| Latitude: ci upper | -0.0107872 | -0.0107872 | -0.0107872 | 1.3e-16 | ok |
| tau2 (between-trial variance) | 0.142134 | 0.142134 | 0.142134 | 2.2e-16 | ok |
| I2 (percent) | 80.1116 | 80.1116 | 80.1116 | 2.8e-14 | ok |
| H2 | 5.02804 | 5.02804 | 5.02804 | 3.6e-15 | ok |
| QE (Q for residual heterogeneity) | 30.7331 | 30.7331 | 30.7331 | 1.7e-13 | ok |
| p value of QE | 0.00121429 | 0.00121429 | 0.00121429 | 5.3e-17 | ok |
| QM (test of the moderator) | 9.9178 | 9.9178 | 9.9178 | 3.4e-14 | ok |
| p value of QM | 0.00163688 | 0.00163688 | 0.00163688 | 3.1e-17 | ok |
| R2 (percent) | 55.3133 | 55.3133 | 55.3133 | 4.3e-14 | ok |

### Fixed effects with latitude

| Fixed effects with latitude | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept: estimate | 0.343565 | 0.343565 | 0.343565 | 6.7e-16 | ok |
| Intercept: standard error | 0.0810488 | 0.0810488 | 0.0810488 | 2.8e-17 | ok |
| Intercept: z value | 4.23899 | 4.23899 | 4.23899 | 6.2e-15 | ok |
| Intercept: p value | 2.24532e-05 | 2.24532e-05 | 2.24532e-05 | 6.2e-19 | ok |
| Intercept: ci lower | 0.184712 | 0.184712 | 0.184712 | 5.0e-16 | ok |
| Intercept: ci upper | 0.502417 | 0.502417 | 0.502417 | 7.8e-16 | ok |
| Latitude: estimate | -0.0292369 | -0.0292369 | -0.0292369 | 5.6e-17 | ok |
| Latitude: standard error | 0.00265243 | 0.00265243 | 0.00265243 | 3.5e-18 | ok |
| Latitude: z value | -11.0227 | -11.0227 | -11.0227 | 2.5e-14 | ok |
| Latitude: p value | 2.97014e-28 | 2.97014e-28 | 2.97014e-28 | 1.6e-41 | ok |
| Latitude: ci lower | -0.0344356 | -0.0344356 | -0.0344356 | 3.5e-17 | ok |
| Latitude: ci upper | -0.0240383 | -0.0240383 | -0.0240383 | 2.8e-17 | ok |
| QE (Q for residual heterogeneity) | 30.7331 | 30.7331 | 30.7331 | 1.7e-13 | ok |
| QM (test of the moderator) | 121.5 | 121.5 | 121.5 | 1.6e-13 | ok |
| p value of QM | 2.97014e-28 | 2.97014e-28 | 2.97014e-28 | 2.9e-41 | ok |

### anova() of the latitude coefficient

| anova() of the latitude coefficient | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| QM | 9.9178 | 9.9178 | 9.9178 | 3.4e-14 | ok |
| p value | 0.00163688 | 0.00163688 | 0.00163688 | 3.1e-17 | ok |

### Predicted risk ratio

| Predicted risk ratio | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Latitude 15: prediction | 0.813384 | 0.813384 | 0.813384 | 2.2e-16 | ok |
| Latitude 15: CI lower | 0.547437 | 0.547437 | 0.547437 | 7.8e-16 | ok |
| Latitude 15: CI upper | 1.20853 | 1.20853 | 1.20853 | 2.2e-15 | ok |
| Latitude 15: prediction interval lower | 0.351736 | 0.351736 | 0.351736 | 1.1e-15 | ok |
| Latitude 15: prediction interval upper | 1.88094 | 1.88094 | 1.88094 | 4.0e-15 | ok |
| Latitude 35: prediction | 0.459396 | 0.459396 | 0.459396 | 4.4e-16 | ok |
| Latitude 35: CI lower | 0.35207 | 0.35207 | 0.35207 | 2.2e-16 | ok |
| Latitude 35: CI upper | 0.59944 | 0.59944 | 0.59944 | 1.0e-15 | ok |
| Latitude 35: prediction interval lower | 0.209462 | 0.209462 | 0.209462 | 5.8e-16 | ok |
| Latitude 35: prediction interval upper | 1.00755 | 1.00755 | 1.00755 | 1.3e-15 | ok |
| Latitude 55: prediction | 0.259465 | 0.259465 | 0.259465 | 5.0e-16 | ok |
| Latitude 55: CI lower | 0.159354 | 0.159354 | 0.159354 | 7.2e-16 | ok |
| Latitude 55: CI upper | 0.422468 | 0.422468 | 0.422468 | 8.3e-16 | ok |
| Latitude 55: prediction interval lower | 0.107059 | 0.107059 | 0.107059 | 3.5e-16 | ok |
| Latitude 55: prediction interval upper | 0.628831 | 0.628831 | 0.628831 | 2.4e-15 | ok |

### Figure

Each panel is drawn by that language's own `regplot`: points scaled by their precision, the fitted line from the EB regression and its 95% confidence band.

**R**

![Regression of the log risk ratio on absolute latitude, R](fig_berkey1995_R.png)

**Python**

![Regression of the log risk ratio on absolute latitude, Python](fig_berkey1995_Python.png)

**Julia**

![Regression of the log risk ratio on absolute latitude, Julia](fig_berkey1995_Julia.png)

## Compared with R

The tables above set the R value beside the Python and Julia value for 63 quantities. The largest absolute difference from R in any of them is 2.8e-13;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json`, `results_Python.json` and `results_Julia.json`. The EB estimate of tau2 is a closed-form iteration (not a general numerical optimiser), which is why the three languages agree this closely.

## How to read it

- **Overall heterogeneity.** With no moderator, the pooled risk ratio is 0.49, but I2 is 92 percent: the trials disagree far more than sampling error allows, so the pooled value alone is not a good summary.
- **Latitude explains a good share of it.** Each extra degree of latitude lowers the log risk ratio by about 0.029 (a risk ratio multiplied by 0.972), and the Wald test gives p = 0.0016. The pseudo-R2 of 55 percent is the share of the between-trial variance accounted for, with the usual caveat that it is unstable when only 13 trials are available.
- **Some heterogeneity remains.** The residual tau2 is 0.142 and the residual Q test is still significant (p = 0.0012), so latitude is not the whole story.
- **Fixed versus random.** The fixed-effects regression gives a slope of -0.0292 with a standard error of 0.0027, a much narrower interval than the random-effects one (0.0091), because it ignores the residual variance between trials. With a significant residual Q test the random-effects standard error is the honest one.
- **Predictions.** The predicted risk ratios (0.81 at 15 degrees, 0.46 at 35, 0.26 at 55) are for the average trial at that latitude. The prediction intervals (0.35 to 1.88 at 15 degrees) are wide because they also include the residual between-trial variance. Latitude is an observational, trial-level covariate, so the association is not a causal effect of latitude.
- **Not yet available.** Nothing needed for this page was missing: every call used here works in all three languages.

Inspired by the Berkey et al. (1995) analysis described on the metafor project site (https://www.metafor-project.org/doku.php/analyses:berkey1995); see the original for the R version. The code, text and figures on this page were written for this project.
