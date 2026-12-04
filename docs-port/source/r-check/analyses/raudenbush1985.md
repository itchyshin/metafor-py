# Numbers checked against R: Teacher expectancy: random effects, a moderator, predictions and BLUPs

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Teacher expectancy: random effects, a moderator, predictions and BLUPs</p>
```

This page is for readers who want to see how closely the numbers of [Teacher expectancy: random effects, a moderator, predictions and BLUPs](../../analyses/raudenbush1985.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Teacher expectancy: random effects, a moderator, predictions and BLUPs](../../analyses/raudenbush1985.md)

```{raw} html
<p class="count-line" data-n="76" data-big="3.6e-14" data-bad="0"><strong>Values listed on this page: 76</strong> (Python beside R, in the tables below). Largest difference 3.6e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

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

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![regression plot, R](../../analyses/raudenbush1985_files/regplot_R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 76 quantities. The largest absolute difference from R in any of them is 3.6e-14 (for: Residual I^2 (%)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The estimate, standard errors and the Q test are closed-form given tau^2, and tau^2 itself is found by an iterative search; the largest difference is 3.6e-14.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
