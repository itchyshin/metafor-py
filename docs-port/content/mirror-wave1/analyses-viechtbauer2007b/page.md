# Random-effects models and moderators: St. John's wort for depression

## Description

A random-effects model for a meta-analysis estimates an average effect and the variance of the true effects around it (tau2). If the studies differ in
measurable ways, those differences can be added to the model as moderators, which turns it into a mixed-effects meta-regression: the average effect
becomes a function of the moderators, and tau2 now describes the heterogeneity that is left over. This page works through the sequence on a real data
set, `dat.linde2005` from the metadat package (the companion packages metadat for Python and Metadat.jl for Julia hold the same data): 26 randomised trials of
extracts of St. John's wort (Hypericum perforatum) against placebo, with response to treatment as the outcome.

The effect size is the log risk ratio of response (treatment against placebo), computed with `escalc`. The page fits an equal-effects model and a random-effects
model with the DerSimonian-Laird estimator, then mixed-effects models with publication year and with a binary indicator of whether the trial sample was restricted to
patients with major depression, obtains predictions for new moderator values with `predict(newmods = ...)`, and draws a regression plot with `regplot`. The same code is run in R metafor 5.3-4,
metafor for Python and metafor for Julia. Two trials have missing counts or a missing year and are dropped from the fits; each language reports this.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute log risk ratios and sampling variances with `escalc`; centre the publication year at 1990.
2. Fit the equal-effects model and the random-effects model (DL) and look at heterogeneity.
3. Fit mixed-effects models with year, with the major-depression indicator, and with both (REML).
4. Predict risk ratios for the years 1980, 1990 and 2000 with `predict` and `newmods`, back-transformed with `exp`.
5. Draw the regression plot from a grid of predictions passed to `regplot`.
6. Compare the numbers across languages.

### R

```r
# Random-effects models and moderators: St. John's wort for depression (risk ratios)
library(metafor)

# Log risk ratios of response, treatment versus placebo (studies with missing counts get NA)
dat <- escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.linde2005)
dat$yearc <- dat$year - 1990   # publication year centred at 1990

# Equal-effects and random-effects (DerSimonian-Laird) models
res_ee <- rma(yi, vi, data = dat, method = "EE")
res_dl <- rma(yi, vi, data = dat, method = "DL")
res_dl
predict(res_dl, transf = exp)

# Mixed-effects models with one moderator each, and with both (REML)
res_year  <- rma(yi, vi, mods = ~ yearc, data = dat, method = "DL")
res_major <- rma(yi, vi, mods = ~ major, data = dat, method = "DL")
res_both  <- rma(yi, vi, mods = ~ yearc + major, data = dat, method = "REML")
res_year

# Predicted risk ratios at chosen publication years
pred <- predict(res_year, newmods = c(1980 - 1990, 1990 - 1990, 2000 - 1990), transf = exp)
pred

# Regression plot: log risk ratio against publication year with confidence and prediction bands
png("regplot-R.png", width = 700, height = 520, res = 110)
xs <- seq(-10, 12, length.out = 23)                      # grid of centred years
pred_grid <- predict(res_year, newmods = xs)            # predictions on the log scale, passed to regplot
regplot(res_year, mod = "yearc", pred = pred_grid, xvals = xs, pi = TRUE,
        xlab = "Year (centred at 1990)", ylab = "Log risk ratio")
dev.off()
```

### Python

```python
# Random-effects models and moderators: St. John's wort for depression (risk ratios)
import numpy as np
import pandas as pd
import metadat
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Log risk ratios of response, treatment versus placebo (studies with missing counts get NA)
dat = pd.DataFrame(metadat.load("dat.linde2005"))
es = mf.escalc("RR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
dat["yi"], dat["vi"] = np.asarray(es["yi"]), np.asarray(es["vi"])
dat["yearc"] = dat["year"] - 1990   # publication year centred at 1990

# Equal-effects and random-effects (DerSimonian-Laird) models
res_ee = mf.rma_uni(dat["yi"], dat["vi"], data=dat, method="EE")
res_dl = mf.rma_uni(dat["yi"], dat["vi"], data=dat, method="DL")
print(res_dl)
print(mf.predict(res_dl, transf=np.exp))

# Mixed-effects models with one moderator each, and with both (REML)
res_year = mf.rma_uni(dat["yi"], dat["vi"], mods="~ yearc", data=dat, method="DL")
res_major = mf.rma_uni(dat["yi"], dat["vi"], mods="~ major", data=dat, method="DL")
res_both = mf.rma_uni(dat["yi"], dat["vi"], mods="~ yearc + major", data=dat, method="REML")
print(res_year)

# Predicted risk ratios at chosen publication years
pred = mf.predict(res_year, newmods=[1980 - 1990, 1990 - 1990, 2000 - 1990], transf=np.exp)
print(pred)

# Regression plot: log risk ratio against publication year with confidence and prediction bands
plt.figure(figsize=(7, 5.2))
xs = np.linspace(-10, 12, 23)                             # grid of centred years
pred_grid = mf.predict(res_year, newmods=xs)               # predictions on the log scale, passed to regplot
mf.regplot(res_year, mod="yearc", pred=pred_grid, xvals=xs, pi=True,
           xlab="Year (centred at 1990)", ylab="Log risk ratio")
plt.savefig("regplot-Python.png", dpi=110)
```

### Julia

```julia
# Random-effects models and moderators: St. John's wort for depression (risk ratios)
using Metafor, Metadat, CairoMakie

# Log risk ratios of response, treatment versus placebo (studies with missing counts get NA)
d = Metadat.dat_linde2005()
es = escalc("RR"; ai = d.ai, n1i = d.n1i, ci = d.ci, n2i = d.n2i)
dat = (yi = es.yi, vi = es.vi, yearc = d.year .- 1990, major = d.major)   # publication year centred at 1990

# Equal-effects and random-effects (DerSimonian-Laird) models
res_ee = rma_uni(dat.yi, dat.vi; method = "EE")
res_dl = rma_uni(dat.yi, dat.vi; method = "DL")
display(res_dl)
display(predict(res_dl; transf = exp))

# Mixed-effects models with one moderator each, and with both (REML)
res_year = rma_uni(dat.yi, dat.vi; mods = "~ yearc", data = dat, method = "DL")
res_major = rma_uni(dat.yi, dat.vi; mods = "~ major", data = dat, method = "DL")
res_both = rma_uni(dat.yi, dat.vi; mods = "~ yearc + major", data = dat, method = "REML")
display(res_year)

# Predicted risk ratios at chosen publication years
pred = predict(res_year; newmods = [1980 - 1990, 1990 - 1990, 2000 - 1990], transf = exp)
display(pred)

# Regression plot: log risk ratio against publication year with confidence and prediction bands
xs = collect(range(-10, 12, length = 23))                 # grid of centred years
pred_grid = predict(res_year; newmods = xs)                # predictions on the log scale, passed to regplot
regplot(res_year; mod = "yearc", pred = pred_grid, xvals = xs, pi = true,
        xlab = "Year (centred at 1990)", ylab = "Log risk ratio", file = "regplot-Julia.png")
```

These snippets run on their own once the package and the data package are installed. The scripts that produced the saved results (`analyses-viechtbauer2007b.R`, `analyses-viechtbauer2007b.py`, `analyses-viechtbauer2007b.jl`)
run these snippets and additionally write the numbers to a results file.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Studies used | 24 of 26 (two have missing counts or year) |
| Pooled risk ratio, random effects (95% CI) | 1.741 (1.433 to 2.116) |
| tau2 (DL), I2 | 0.1390, 72.8% |
| Slope of log risk ratio per year | -0.0679 (p = 0.0004) |
| R2 for publication year | 30.3% |
| Predicted risk ratio in 1980, 1990, 2000 | 5.33, 2.70, 1.37 |

### Models without moderators

| Equal-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log risk ratio | 0.339256 | 0.339256 | 0.339256 | 5.6e-16 | ok |
| Standard error | 0.0455681 | 0.0455681 | 0.0455681 | 2.1e-17 | ok |
| Q statistic (23 df) | 84.438 | 84.438 | 84.438 | 2.8e-14 | ok |
| p value of the Q test | 5.98194e-09 | 5.98194e-09 | 5.98194e-09 | 6.5e-23 | ok |
| Log-likelihood | -36.4004 | -36.4004 | -36.4004 | 7.1e-15 | ok |

| Random-effects model (DL) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 | 0.139024 | 0.139024 | 0.139024 | 2.5e-16 | ok |
| I2 (%) | 72.7611 | 72.7611 | 72.7611 | 0 | ok |
| H2 | 3.67122 | 3.67122 | 3.67122 | 3.1e-15 | ok |
| Pooled log risk ratio | 0.554734 | 0.554734 | 0.554734 | 3.3e-16 | ok |
| Standard error | 0.0994873 | 0.0994873 | 0.0994873 | 2.8e-17 | ok |
| CI lower | 0.359742 | 0.359742 | 0.359742 | 3.3e-16 | ok |
| CI upper | 0.749726 | 0.749726 | 0.749726 | 7.8e-16 | ok |
| p value | 2.46214e-08 | 2.46214e-08 | 2.46214e-08 | 9.6e-23 | ok |

| Predicted risk ratio at the pooled estimate (DL) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Risk ratio | 1.74148 | 1.74148 | 1.74148 | 6.7e-16 | ok |
| CI lower | 1.43296 | 1.43296 | 1.43296 | 5.8e-15 | ok |
| CI upper | 2.11642 | 2.11642 | 2.11642 | 4.4e-15 | ok |
| Prediction interval lower | 0.817403 | 0.817403 | 0.817403 | 2.1e-15 | ok |
| Prediction interval upper | 3.71022 | 3.71022 | 3.71022 | 7.5e-15 | ok |

### Models with moderators

| Mixed-effects model with publication year (DL) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Residual tau2 | 0.0968609 | 0.0968609 | 0.0968609 | 3.9e-16 | ok |
| Residual I2 (%) | 64.5248 | 64.5248 | 64.5248 | 5.7e-14 | ok |
| R2 (%) | 30.3278 | 30.3278 | 30.3278 | 2.2e-13 | ok |
| QE (22 df) | 62.0152 | 62.0152 | 62.0152 | 1.4e-13 | ok |
| QM (1 df) | 12.4832 | 12.4832 | 12.4832 | 1.0e-13 | ok |
| p value of QM | 0.000410622 | 0.000410622 | 0.000410622 | 1.8e-17 | ok |
| Intercept | 0.993524 | 0.993524 | 0.993524 | 1.9e-15 | ok |
| Slope | -0.0678992 | -0.0678992 | -0.0678992 | 1.4e-16 | ok |
| Standard error of intercept | 0.159141 | 0.159141 | 0.159141 | 3.6e-16 | ok |
| Standard error of slope | 0.0192177 | 0.0192177 | 0.0192177 | 4.2e-17 | ok |
| p value of slope | 0.000410622 | 0.000410622 | 0.000410622 | 1.8e-17 | ok |
| Slope CI lower | -0.105565 | -0.105565 | -0.105565 | 4.2e-17 | ok |
| Slope CI upper | -0.0302332 | -0.0302332 | -0.0302332 | 3.3e-16 | ok |

| Mixed-effects model with major depression sample (DL) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Residual tau2 | 0.123636 | 0.123636 | 0.123636 | 3.2e-16 | ok |
| R2 (%) | 11.0682 | 11.0682 | 11.0682 | 1.9e-13 | ok |
| QM (1 df) | 5.62788 | 5.62788 | 5.62788 | 2.8e-14 | ok |
| p value of QM | 0.017677 | 0.017677 | 0.017677 | 3.4e-16 | ok |
| Intercept | 0.837455 | 0.837455 | 0.837455 | 5.6e-16 | ok |
| Coefficient of major | -0.46799 | -0.46799 | -0.46799 | 1.4e-15 | ok |
| Standard error of coefficient | 0.197271 | 0.197271 | 0.197271 | 1.1e-16 | ok |
| p value of coefficient | 0.017677 | 0.017677 | 0.017677 | 2.7e-16 | ok |

| Mixed-effects model with both moderators (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Residual tau2 | 0.12535 | 0.12535 | 0.12535 | 5.6e-17 | ok |
| R2 (%) | 34.8655 | 34.8655 | 34.8655 | 2.8e-14 | ok |
| QM (2 df) | 11.3277 | 11.3277 | 11.3277 | 2.3e-14 | ok |
| p value of QM | 0.00346918 | 0.00346918 | 0.00346918 | 3.1e-17 | ok |
| Intercept | 1.01342 | 1.01342 | 1.01342 | 2.2e-15 | ok |
| Slope of year | -0.0684057 | -0.0684057 | -0.0684057 | 1.1e-16 | ok |
| Coefficient of major | -0.00929432 | -0.00929432 | -0.00929432 | 1.1e-15 | ok |
| Standard error of year slope | 0.0285879 | 0.0285879 | 0.0285879 | 2.8e-17 | ok |
| Standard error of major | 0.275978 | 0.275978 | 0.275978 | 3.3e-16 | ok |
| Log-likelihood | -16.8082 | -16.8082 | -16.8082 | 3.9e-14 | ok |

### Predictions from the year model

The values are risk ratios (the exponential of the predicted log risk ratio) with 95% confidence and prediction intervals.

| Predicted risk ratios from the year model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| 1980: risk ratio | 5.32555 | 5.32555 | 5.32555 | 1.7e-14 | ok |
| 1980: CI lower | 2.75401 | 2.75401 | 2.75401 | 1.0e-14 | ok |
| 1980: CI upper | 10.2982 | 10.2982 | 10.2982 | 1.1e-14 | ok |
| 1980: PI lower | 2.16885 | 2.16885 | 2.16885 | 9.8e-15 | ok |
| 1980: PI upper | 13.0767 | 13.0767 | 13.0767 | 1.6e-14 | ok |
| 1990: risk ratio | 2.70073 | 2.70073 | 2.70073 | 1.8e-15 | ok |
| 1990: CI lower | 1.97706 | 1.97706 | 1.97706 | 4.9e-15 | ok |
| 1990: CI upper | 3.68929 | 3.68929 | 3.68929 | 1.8e-15 | ok |
| 1990: PI lower | 1.36126 | 1.36126 | 1.36126 | 9.3e-15 | ok |
| 1990: PI upper | 5.35823 | 5.35823 | 5.35823 | 1.2e-14 | ok |
| 2000: risk ratio | 1.36962 | 1.36962 | 1.36962 | 2.7e-15 | ok |
| 2000: CI lower | 1.11195 | 1.11195 | 1.11195 | 4.0e-15 | ok |
| 2000: CI upper | 1.68699 | 1.68699 | 1.68699 | 5.6e-15 | ok |
| 2000: PI lower | 0.718867 | 0.718867 | 0.718867 | 2.3e-15 | ok |
| 2000: PI upper | 2.60946 | 2.60946 | 2.60946 | 1.2e-14 | ok |

### Figures

Regression plot of the log risk ratio on publication year (centred at 1990) from the DL mixed-effects model, with the 95% confidence band (dashed) and the 95% prediction band (dotted);
the area of each point is proportional to the study's weight.

![R regression plot](regplot-R.png)
![Python regression plot](regplot-Python.png)
![Julia regression plot](regplot-Julia.png)

## Compared with R

The tables above set R beside Python and Julia for 64 quantities. The largest absolute difference from R is 2.2e-13 (row: R2 (%)); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The DL and equal-effects fits are closed form, so those
agree to rounding error; the REML fit with two moderators uses an iterative search and agrees to the tolerance of the optimiser. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

Python's `regplot` also accepts the object returned by `predict` through its `pred` argument, as R does, and the page uses it in all three languages.

## How to read it

- **Heterogeneity.** Under the equal-effects model Q = 84.4 on 23 degrees of freedom (p < 0.0001); the DL estimate of tau2 is 0.139 and I2 is 73 percent. The trials disagree
  by more than chance. The pooled risk ratio is 1.74 with a prediction interval of 0.82 to 3.71, so a new trial could plausibly show a small
  harm or a large benefit.
- **Year explains a part of it.** The slope of the log risk ratio on year is -0.068 per year (p = 0.0004); the risk ratio falls by a factor of about 0.51 per ten years. Year
  accounts for 30 percent of the heterogeneity (R2) and the residual tau2 drops from 0.139 to 0.097. Residual heterogeneity remains substantial (QE test p < 0.0001).
- **Predictions.** At the 1990 baseline the predicted risk ratio is 2.70 (95% CI 1.98 to 3.69); for 1980 it is 5.33, and for 2000
  1.37. Only one trial predates 1987, so the 1980 prediction leans on very few trials near the edge of the data, and its confidence interval is wide.
- **Major depression.** The indicator for samples restricted to major depression has a coefficient of -0.47 on the log scale (p = 0.018) and explains 11 percent of the heterogeneity on its own.
  Entered together with year, its coefficient is -0.009, so it adds little beyond year here, which is consistent with the two moderators overlapping (this page does not examine that), and this is an observational comparison across trials.
- **A moderator effect is an association between trials.** Later trials differ from earlier ones in many ways (sample size, population, outcome definition, and more), so the year slope should not be read as a causal effect of time. Small-study effects could also
  contribute: in the figure the largest log risk ratios come from the lightest points, the smallest trials.
- **Which tau2 estimator.** DL is used here so the page follows the classic random-effects approach; REML is used for the model with two moderators. With few studies the choice can matter (see the page on variance estimators).
- **Credit.** Inspired by Viechtbauer (2007), "Accounting for heterogeneity via random-effects models and moderator analyses in meta-analysis", Zeitschrift fuer Psychologie / Journal of Psychology, 215(2), 104-121; see the original wiki page at https://www.metafor-project.org/doku.php/analyses:viechtbauer2007b for the R version. The code and the text on this page were written for this project.
