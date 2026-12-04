# Numbers checked against R: Random-effects models and moderators: St. John's wort for depression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Random-effects models and moderators: St. John&#x27;s wort for depression</p>
```

This page is for readers who want to see how closely the numbers of [Random-effects models and moderators: St. John's wort for depression](../../analyses/viechtbauer2007b.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Random-effects models and moderators: St. John's wort for depression](../../analyses/viechtbauer2007b.md)

```{raw} html
<p class="count-line" data-n="64" data-big="2.2e-13" data-bad="0"><strong>Values listed on this page: 64</strong> (Python beside R, in the tables below). Largest difference 2.2e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Models without moderators

| Equal-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio | 0.339256 | 0.339256 | 5.6e-16 | ok |
| Standard error | 0.0455681 | 0.0455681 | 2.1e-17 | ok |
| Q statistic (23 df) | 84.438 | 84.438 | 2.8e-14 | ok |
| p value of the Q test | 5.98194e-09 | 5.98194e-09 | 6.5e-23 | ok |
| Log-likelihood | -36.4004 | -36.4004 | 7.1e-15 | ok |

| Random-effects model (DL) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 | 0.139024 | 0.139024 | 2.5e-16 | ok |
| I2 (%) | 72.7611 | 72.7611 | 0 | ok |
| H2 | 3.67122 | 3.67122 | 3.1e-15 | ok |
| Pooled log risk ratio | 0.554734 | 0.554734 | 3.3e-16 | ok |
| Standard error | 0.0994873 | 0.0994873 | 2.8e-17 | ok |
| CI lower | 0.359742 | 0.359742 | 5.6e-17 | ok |
| CI upper | 0.749726 | 0.749726 | 2.2e-16 | ok |
| p value | 2.46214e-08 | 2.46214e-08 | 9.6e-23 | ok |

| Predicted risk ratio at the pooled estimate (DL) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Risk ratio | 1.74148 | 1.74148 | 6.7e-16 | ok |
| CI lower | 1.43296 | 1.43296 | 5.1e-15 | ok |
| CI upper | 2.11642 | 2.11642 | 4.4e-15 | ok |
| Prediction interval lower | 0.817403 | 0.817403 | 6.7e-16 | ok |
| Prediction interval upper | 3.71022 | 3.71022 | 8.9e-16 | ok |

### Models with moderators

| Mixed-effects model with publication year (DL) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Residual tau2 | 0.0968609 | 0.0968609 | 3.9e-16 | ok |
| Residual I2 (%) | 64.5248 | 64.5248 | 4.3e-14 | ok |
| R2 (%) | 30.3278 | 30.3278 | 2.2e-13 | ok |
| QE (22 df) | 62.0152 | 62.0152 | 1.4e-13 | ok |
| QM (1 df) | 12.4832 | 12.4832 | 8.9e-14 | ok |
| p value of QM | 0.000410622 | 0.000410622 | 1.4e-17 | ok |
| Intercept | 0.993524 | 0.993524 | 1.6e-15 | ok |
| Slope | -0.0678992 | -0.0678992 | 6.9e-17 | ok |
| Standard error of intercept | 0.159141 | 0.159141 | 3.6e-16 | ok |
| Standard error of slope | 0.0192177 | 0.0192177 | 4.2e-17 | ok |
| p value of slope | 0.000410622 | 0.000410622 | 1.4e-17 | ok |
| Slope CI lower | -0.105565 | -0.105565 | 2.8e-17 | ok |
| Slope CI upper | -0.0302332 | -0.0302332 | 1.8e-16 | ok |

| Mixed-effects model with major depression sample (DL) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Residual tau2 | 0.123636 | 0.123636 | 3.2e-16 | ok |
| R2 (%) | 11.0682 | 11.0682 | 1.9e-13 | ok |
| QM (1 df) | 5.62788 | 5.62788 | 2.8e-14 | ok |
| p value of QM | 0.017677 | 0.017677 | 3.4e-16 | ok |
| Intercept | 0.837455 | 0.837455 | 4.4e-16 | ok |
| Coefficient of major | -0.46799 | -0.46799 | 1.4e-15 | ok |
| Standard error of coefficient | 0.197271 | 0.197271 | 2.8e-17 | ok |
| p value of coefficient | 0.017677 | 0.017677 | 2.7e-16 | ok |

| Mixed-effects model with both moderators (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Residual tau2 | 0.12535 | 0.12535 | 5.6e-17 | ok |
| R2 (%) | 34.8655 | 34.8655 | 2.8e-14 | ok |
| QM (2 df) | 11.3277 | 11.3277 | 5.3e-15 | ok |
| p value of QM | 0.00346918 | 0.00346918 | 3.1e-17 | ok |
| Intercept | 1.01342 | 1.01342 | 2.2e-15 | ok |
| Slope of year | -0.0684057 | -0.0684057 | 1.1e-16 | ok |
| Coefficient of major | -0.00929432 | -0.00929432 | 6.0e-16 | ok |
| Standard error of year slope | 0.0285879 | 0.0285879 | 2.4e-17 | ok |
| Standard error of major | 0.275978 | 0.275978 | 3.3e-16 | ok |
| Log-likelihood | -16.8082 | -16.8082 | 3.9e-14 | ok |

### Predictions from the year model

| Predicted risk ratios from the year model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 1980: risk ratio | 5.32555 | 5.32555 | 1.2e-14 | ok |
| 1980: CI lower | 2.75401 | 2.75401 | 4.0e-15 | ok |
| 1980: CI upper | 10.2982 | 10.2982 | 1.1e-14 | ok |
| 1980: PI lower | 2.16885 | 2.16885 | 4.0e-15 | ok |
| 1980: PI upper | 13.0767 | 13.0767 | 1.6e-14 | ok |
| 1990: risk ratio | 2.70073 | 2.70073 | 1.8e-15 | ok |
| 1990: CI lower | 1.97706 | 1.97706 | 2.9e-15 | ok |
| 1990: CI upper | 3.68929 | 3.68929 | 1.8e-15 | ok |
| 1990: PI lower | 1.36126 | 1.36126 | 6.9e-15 | ok |
| 1990: PI upper | 5.35823 | 5.35823 | 5.3e-15 | ok |
| 2000: risk ratio | 1.36962 | 1.36962 | 2.2e-15 | ok |
| 2000: CI lower | 1.11195 | 1.11195 | 3.8e-15 | ok |
| 2000: CI upper | 1.68699 | 1.68699 | 4.0e-15 | ok |
| 2000: PI lower | 0.718867 | 0.718867 | 1.6e-15 | ok |
| 2000: PI upper | 2.60946 | 2.60946 | 8.0e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R regression plot](../../analyses/viechtbauer2007b_files/regplot-R.png)

## Summary of the check

The tables above set Python beside R for 64 quantities. The largest absolute difference from R is 2.2e-13 (row: R2 (%)); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The DL and equal-effects fits are closed form, so those
agree to rounding error; the REML fit with two moderators uses an iterative search and agrees to the tolerance of the optimiser. Every value was produced by the scripts in this folder and written to
`results_R.json` and `results_Python.json`.

Python's `regplot` also accepts the object returned by `predict` through its `pred` argument, as R does, and the page uses it.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
