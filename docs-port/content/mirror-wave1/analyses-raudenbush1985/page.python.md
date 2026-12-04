# Teacher expectancy: random effects, a moderator, predictions and BLUPs

## Description

Do teachers' expectations about pupils change pupils' measured ability? A classic meta-analysis of 19 experiments (the data set
`dat.raudenbush1985`, from the metadat package in R and its companion in Python) asks exactly that. Each study reports a standardised
mean difference `yi` between pupils whose teachers were told to expect a gain and pupils whose teachers were not, with sampling variance
`vi`. The data also record how many weeks the teacher had known the pupils before the expectancy was induced (`weeks`).

This page works through four standard steps on those data: a random-effects model with the REML estimator of the between-study variance,
a meta-regression on `weeks`, predictions of the average effect at chosen values of `weeks`, and best linear unbiased predictions (BLUPs) of each study's true effect.
It ends with a regression plot. The same code runs in R metafor 5.3-4 and metafor for Python, and every number below
comes from running it in both.

The page is an original write-up. It was inspired by the worked analyses of these data on the metafor project site (see the credit line at the end).

Versions: R metafor 5.3-4, Python metafor.

## Steps

1. Load the data: 19 studies, with `yi`, `vi` and `weeks`.
2. Fit the random-effects model by REML and read off the average effect, tau^2, I^2 and the Q test.
3. Add `weeks` as a moderator and read off the slope, the residual heterogeneity and R^2.
4. Predict the average effect at 0, 4, 10 and 20 weeks, with confidence intervals (for the average effect) and prediction intervals (for a new study).
5. Compute BLUPs for each study, from the model without and with the moderator.
6. Draw the regression plot.
7. Compare the numbers with R.

### Python

```python
# Teacher expectancy meta-analysis (19 studies): random effects, a moderator, predictions, BLUPs, regression plot
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf

d = metadat.load("dat.raudenbush1985")   # dict of arrays: yi (standardised mean differences), vi (sampling variances), weeks (weeks of prior contact)
yi, vi = d["yi"], d["vi"]
weeks = np.asarray(d["weeks"], dtype=float)

# Intercept-only random-effects model, REML estimate of tau^2
fit = mf.rma(yi, vi, method="REML")
print(fit.beta, fit.tau2)

# Add the weeks of prior teacher-student contact as a moderator
fit_w = mf.rma(yi, vi, mods=weeks, method="REML")
print(fit_w.beta, fit_w.QM, fit_w.R2)

# Predicted average effect (with confidence and prediction intervals) at 0, 4, 10 and 20 weeks
pr = mf.predict(fit_w, newmods=np.array([[0.0], [4.0], [10.0], [20.0]]))
print(pr.pred, pr.pi_lb, pr.pi_ub)

# Best linear unbiased predictions of the true effect of each study, without and with the moderator
bl = mf.blup(fit)
bl_w = mf.blup(fit_w)
print(bl.pred[:3], bl_w.pred[:3])

# Regression plot: observed effects, regression line, confidence region and prediction region
fig, ax = plt.subplots(figsize=(7, 5))
mf.regplot(fit_w, pi=True, xlab="Weeks of prior contact", ylab="Standardised mean difference", ax=ax)
fig.savefig("regplot_Python.png", dpi=200)
```

### R

```r
# Teacher expectancy meta-analysis (19 studies): random effects, a moderator, predictions, BLUPs, regression plot
library(metafor)

dat <- dat.raudenbush1985   # standardised mean differences (yi), sampling variances (vi), weeks of prior contact (weeks)

# Intercept-only random-effects model, REML estimate of tau^2
fit <- rma(yi, vi, data = dat, method = "REML")
fit

# Add the weeks of prior teacher-student contact as a moderator
fit_w <- rma(yi, vi, mods = ~ weeks, data = dat, method = "REML")
fit_w

# Predicted average effect (with confidence and prediction intervals) at 0, 4, 10 and 20 weeks
pr <- predict(fit_w, newmods = c(0, 4, 10, 20))
pr

# Best linear unbiased predictions of the true effect of each study, without and with the moderator
bl   <- blup(fit)
bl_w <- blup(fit_w)
head(bl, 3)
head(bl_w, 3)

# Regression plot: observed effects, regression line, confidence region and prediction region
png("regplot_R.png", width = 1400, height = 1000, res = 200)
regplot(fit_w, mod = "weeks", pi = TRUE, xlab = "Weeks of prior contact", ylab = "Standardised mean difference")
dev.off()
```

The snippets run on their own once the packages are installed. The scripts that produced the saved
results (`raudenbush1985.R`, `raudenbush1985.py`) run these snippets and also write the numbers to the results files.
In the Python calls the moderator is passed as a plain numeric vector, because these versions take a matrix or vector rather than an R formula; a single moderator needs no formula.

## Results

The tables show the Python value, the R 5.3-4 value and their difference.

| Quantity | R metafor 5.3-4 |
|---|---|
| Average effect (standard error) | 0.0837 (0.0516) |
| 95% confidence interval | -0.0175 to 0.1849 |
| tau^2, I^2 | 0.0188, 41.9% |
| Q test (18 df) | 35.83, p = 0.0074 |
| Slope on weeks (standard error) | -0.0157 (0.0057), p = 0.0061 |
| R^2 of the moderator | 40.6% |

### Random-effects model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (average effect) | 0.0837082 | 0.0837082 | 1.4e-17 | ok |
| Standard error | 0.0516457 | 0.0516457 | 1.4e-17 | ok |
| z value | 1.62082 | 1.62082 | 2.0e-15 | ok |
| p value | 0.105057 | 0.105057 | 2.9e-16 | ok |
| CI lower | -0.0175154 | -0.0175154 | 6.9e-18 | ok |
| CI upper | 0.184932 | 0.184932 | 1.4e-16 | ok |
| tau^2 (REML) | 0.0188263 | 0.0188263 | 0 | ok |
| SE of tau^2 | 0.0155273 | 0.0155273 | 5.2e-18 | ok |
| I^2 (%) | 41.8571 | 41.8571 | 1.4e-14 | ok |
| H^2 | 1.7199 | 1.7199 | 2.2e-16 | ok |
| Q statistic (18 df) | 35.8295 | 35.8295 | 1.4e-14 | ok |
| p value of the Q test | 0.00741931 | 0.00741931 | 2.6e-18 | ok |

### Meta-regression on weeks

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.19416 | 0.19416 | 2.2e-16 | ok |
| Slope per week | -0.015743 | -0.015743 | 2.4e-17 | ok |
| SE of intercept | 0.0633499 | 0.0633499 | 2.8e-17 | ok |
| SE of slope | 0.00574492 | 0.00574492 | 8.7e-19 | ok |
| z value of slope | -2.74034 | -2.74034 | 3.1e-15 | ok |
| p value of slope | 0.00613762 | 0.00613762 | 7.8e-18 | ok |
| Slope CI lower | -0.0270029 | -0.0270029 | 2.1e-17 | ok |
| Slope CI upper | -0.00448318 | -0.00448318 | 8.7e-19 | ok |
| Residual tau^2 | 0.0111766 | 0.0111766 | 4.3e-17 | ok |
| SE of residual tau^2 | 0.0128261 | 0.0128261 | 2.9e-17 | ok |
| Residual I^2 (%) | 29.3996 | 29.3996 | 3.6e-14 | ok |
| R^2 (%) | 40.6334 | 40.6334 | 3.6e-14 | ok |
| QE (17 df) | 27.673 | 27.673 | 1.1e-14 | ok |
| p value of QE | 0.0489071 | 0.0489071 | 1.4e-16 | ok |
| QM (1 df) | 7.50945 | 7.50945 | 2.7e-15 | ok |
| p value of QM | 0.00613762 | 0.00613762 | 9.5e-18 | ok |

### Predictions from the meta-regression

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 0 weeks: predicted effect | 0.19416 | 0.19416 | 2.2e-16 | ok |
| 0 weeks: SE | 0.0633499 | 0.0633499 | 2.8e-17 | ok |
| 0 weeks: CI lower | 0.0699967 | 0.0699967 | 5.6e-17 | ok |
| 0 weeks: CI upper | 0.318324 | 0.318324 | 6.7e-16 | ok |
| 0 weeks: PI lower | -0.0473991 | -0.0473991 | 9.0e-17 | ok |
| 0 weeks: PI upper | 0.435719 | 0.435719 | 2.2e-16 | ok |
| 4 weeks: predicted effect | 0.131188 | 0.131188 | 4.7e-16 | ok |
| 4 weeks: SE | 0.0506353 | 0.0506353 | 4.2e-17 | ok |
| 4 weeks: CI lower | 0.0319446 | 0.0319446 | 8.3e-17 | ok |
| 4 weeks: CI upper | 0.230431 | 0.230431 | 3.6e-16 | ok |
| 4 weeks: PI lower | -0.0985587 | -0.0985587 | 4.2e-17 | ok |
| 4 weeks: PI upper | 0.360935 | 0.360935 | 6.7e-16 | ok |
| 10 weeks: predicted effect | 0.0367299 | 0.0367299 | 3.5e-17 | ok |
| 10 weeks: SE | 0.0486855 | 0.0486855 | 2.1e-17 | ok |
| 10 weeks: CI lower | -0.058692 | -0.058692 | 5.6e-17 | ok |
| 10 weeks: CI upper | 0.132152 | 0.132152 | 2.8e-17 | ok |
| 10 weeks: PI lower | -0.191392 | -0.191392 | 1.1e-16 | ok |
| 10 weeks: PI upper | 0.264852 | 0.264852 | 1.7e-16 | ok |
| 20 weeks: predicted effect | -0.1207 | -0.1207 | 2.9e-16 | ok |
| 20 weeks: SE | 0.0856048 | 0.0856048 | 6.9e-17 | ok |
| 20 weeks: CI lower | -0.288483 | -0.288483 | 2.2e-16 | ok |
| 20 weeks: CI upper | 0.0470819 | 0.0470819 | 6.9e-17 | ok |
| 20 weeks: PI lower | -0.387318 | -0.387318 | 4.4e-16 | ok |
| 20 weeks: PI upper | 0.145918 | 0.145918 | 1.4e-16 | ok |

### BLUPs of the true study effects

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Study 1, random-effects model: BLUP | 0.0543374 | 0.0543374 | 6.9e-18 | ok |
| Study 1, random-effects model: SE | 0.0952821 | 0.0952821 | 2.8e-17 | ok |
| Study 1, random-effects model: PI lower | -0.132412 | -0.132412 | 6.1e-16 | ok |
| Study 1, random-effects model: PI upper | 0.241087 | 0.241087 | 2.2e-16 | ok |
| Study 2, random-effects model: BLUP | 0.100609 | 0.100609 | 4.6e-16 | ok |
| Study 2, random-effects model: SE | 0.104021 | 0.104021 | 1.4e-16 | ok |
| Study 2, random-effects model: PI lower | -0.103269 | -0.103269 | 2.5e-16 | ok |
| Study 2, random-effects model: PI upper | 0.304488 | 0.304488 | 1.7e-16 | ok |
| Study 3, random-effects model: BLUP | -0.00642526 | -0.00642526 | 6.9e-17 | ok |
| Study 3, random-effects model: SE | 0.110418 | 0.110418 | 1.2e-16 | ok |
| Study 3, random-effects model: PI lower | -0.22284 | -0.22284 | 3.1e-16 | ok |
| Study 3, random-effects model: PI upper | 0.209989 | 0.209989 | 1.1e-16 | ok |
| Study 1, meta-regression: BLUP | 0.107296 | 0.107296 | 3.7e-16 | ok |
| Study 1, meta-regression: SE | 0.0870796 | 0.0870796 | 2.8e-17 | ok |
| Study 1, meta-regression: PI lower | -0.0633771 | -0.0633771 | 1.4e-17 | ok |
| Study 1, meta-regression: PI upper | 0.277969 | 0.277969 | 1.1e-16 | ok |
| Study 2, meta-regression: BLUP | -0.0489981 | -0.0489981 | 7.6e-17 | ok |
| Study 2, meta-regression: SE | 0.104504 | 0.104504 | 3.3e-16 | ok |
| Study 2, meta-regression: PI lower | -0.253821 | -0.253821 | 2.2e-16 | ok |
| Study 2, meta-regression: PI upper | 0.155825 | 0.155825 | 2.5e-16 | ok |
| Study 3, meta-regression: BLUP | -0.11498 | -0.11498 | 2.2e-16 | ok |
| Study 3, meta-regression: SE | 0.106355 | 0.106355 | 5.0e-16 | ok |
| Study 3, meta-regression: PI lower | -0.323432 | -0.323432 | 1.1e-16 | ok |
| Study 3, meta-regression: PI upper | 0.0934721 | 0.0934721 | 1.4e-16 | ok |

### Regression plot

The two figures below come from `regplot` in Python and in R, with the confidence region (dark) and the prediction region (light). Point area grows with the weight of the study.

| Python | R |
|---|---|
| ![regression plot, Python](regplot_Python.png) | ![regression plot, R](regplot_R.png) |

The figures are not pixel-identical: R and Python draw with their own graphics engines, so fonts, panel proportions and marker sizes differ. The data points, line and bands are the same.

### Not yet available

None of the options used on this page is missing in the Python copy. Python's `regplot` returns a plot-data object whose prediction part is only partly populated
(the ledger lists it as partial); the line, bands and points drawn above are complete.

## Compared with R

The tables above set the R 5.3-4 value beside the Python value for 76 quantities. The largest absolute difference from R in any of them is 3.6e-14 (for: Residual I^2 (%)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The estimate, standard errors and the Q test are closed-form given tau^2, and tau^2 itself is found by an iterative search; the largest difference is 3.6e-14.

## How to read it

- **Average effect.** Averaged over studies the standardised mean difference is 0.0837 (95% interval -0.0175 to 0.1849). The interval includes zero, so the overall
  evidence for an expectancy effect is weak in this model.
- **Heterogeneity.** The Q test rejects homogeneity (p = 0.0074), and I^2 is 41.9%: a little under half of the variability in observed effects is not sampling error.
- **The moderator.** Each extra week of prior contact lowers the expected effect by about 0.0157 standardised units (p = 0.0061). The moderator explains 40.6% of the heterogeneity;
  residual heterogeneity is still detected (QE p = 0.0489). Fourteen of the 19 studies had 7 weeks of prior contact or fewer and five had 17 or more, with nothing in between, so the slope rests mostly on the contrast between these two groups and says little about the shape of the relation in between.
- **Confidence versus prediction interval.** At 0 weeks the average effect is 0.1942 with a confidence interval of 0.0700 to 0.3183, while a new study could plausibly show anything from -0.0474 to 0.4357.
  The prediction interval adds the residual tau^2, so it is always wider.
- **BLUPs shrink.** The BLUP of a study's true effect lies between its observed effect and the model's average, closer to the average when the study is small or imprecise. Study 1 has observed effect 0.03; its BLUP is 0.0543 without the moderator and 0.1073 with it.
  For study 1 the standard error of the BLUP is smaller than the standard error of its own observed effect, which is the gain from borrowing strength. Report BLUPs for description, not as new data.

## Credit

Inspired by the Raudenbush and Bryk (1985) analysis on the metafor project site (https://www.metafor-project.org/doku.php/analyses:raudenbush1985); see the original for the R version. Text, code and figures on this page were written for this project.
