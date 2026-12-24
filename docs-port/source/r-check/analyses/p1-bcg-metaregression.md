# Numbers checked against R: BCG vaccine trials: a random-effects model and meta-regression on latitude and year

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / BCG vaccine trials: a random-effects model and meta-regression on latitude and year</p>
```

This page is for readers who want to see how closely the numbers of [BCG vaccine trials: a random-effects model and meta-regression on latitude and year](../../analyses/p1-bcg-metaregression.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: BCG vaccine trials: a random-effects model and meta-regression on latitude and year](../../analyses/p1-bcg-metaregression.md)

```{raw} html
<p class="count-line" data-n="57" data-big="8.3e-10" data-bad="0"><strong>Values listed on this page: 57</strong> (Python beside R, in the tables below). Largest difference 8.3e-10; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

res0 <- rma(yi, vi, data = dat, method = "REML")                  # no moderators
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")  # latitude
res2 <- rma(yi, vi, mods = ~ ablat + year, data = dat, method = "REML")

pr <- predict(res1, newmods = c(20, 35, 50))

cat("re estimate", res0$beta, "\n")
cat("re tau2", res0$tau2, "\n")
cat("re I2", res0$I2, "\n")
cat("lat estimate", res1$beta, "\n")
cat("lat se", res1$se, "\n")
cat("lat QM", res1$QM, "\n")
cat("latyear estimate", res2$beta, "\n")
cat("pred estimate", pr$pred, "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
```

## Python beside R

### Random-effects model (k = 13)

| Random-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (log risk ratio) | -0.714532 | -0.714532 | 1.1e-16 | ok |
| standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| z value | -3.97445 | -3.97445 | 4.4e-15 | ok |
| p value | 7.05427e-05 | 7.05427e-05 | 2.2e-19 | ok |
| CI lower | -1.0669 | -1.0669 | 2.9e-15 | ok |
| CI upper | -0.362167 | -0.362167 | 5.0e-16 | ok |
| tau^2 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| standard error of tau^2 | 0.166426 | 0.166426 | 1.4e-16 | ok |
| I^2 (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| H^2 | 12.8558 | 12.8558 | 3.7e-14 | ok |
| Q (df = 12) | 152.233 | 152.233 | 2.6e-13 | ok |
| p value of Q | 1.99676e-26 | 1.99676e-26 | 8.0e-41 | ok |

### Meta-regression on latitude

| Latitude model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.251464 | 0.251464 | 1.2e-15 | ok |
| Slope of latitude | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| standard error of intercept | 0.249104 | 0.249104 | 2.8e-16 | ok |
| standard error of slope | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| z value of slope | -4.04439 | -4.04439 | 0 | ok |
| p value of slope | 5.24586e-05 | 5.24586e-05 | 2.6e-19 | ok |
| CI lower of slope | -0.0432047 | -0.0432047 | 1.4e-17 | ok |
| CI upper of slope | -0.0149986 | -0.0149986 | 2.1e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| I^2 (%) (residual) | 68.3931 | 68.3931 | 2.8e-14 | ok |
| H^2 | 3.16387 | 3.16387 | 4.4e-15 | ok |
| Q (df = 11) | 30.7331 | 30.7331 | 1.7e-13 | ok |
| p value of Q | 0.00121429 | 0.00121429 | 5.1e-17 | ok |
| QM (df = 1) | 16.3571 | 16.3571 | 3.2e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 8.8e-20 | ok |
| R^2 (%) | 75.6245 | 75.6245 | 1.4e-14 | ok |

### Meta-regression on latitude and year

| Latitude and year model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | -3.54551 | -3.54551 | 4.8e-11 | ok |
| Slope of latitude | -0.0280113 | -0.0280113 | 1.4e-14 | ok |
| Slope of year | 0.00190756 | 0.00190756 | 2.6e-14 | ok |
| standard error of intercept | 29.0959 | 29.0959 | 4.5e-11 | ok |
| standard error of latitude slope | 0.010234 | 0.010234 | 1.7e-14 | ok |
| standard error of year slope | 0.0146838 | 0.0146838 | 2.3e-14 | ok |
| p value of latitude slope | 0.00619893 | 0.00619893 | 1.1e-13 | ok |
| p value of year slope | 0.896639 | 0.896639 | 1.3e-12 | ok |
| tau^2 (residual) | 0.110787 | 0.110787 | 4.6e-13 | ok |
| I^2 (%) (residual) | 71.9778 | 71.9778 | 1.8e-10 | ok |
| Q (df = 10) | 28.3251 | 28.3251 | 8.3e-10 | ok |
| QM (df = 2) | 12.2043 | 12.2043 | 4.0e-11 | ok |
| p value of QM | 0.00223811 | 0.00223811 | 4.4e-14 | ok |
| R^2 (%) | 64.6322 | 64.6322 | 1.5e-10 | ok |

### Predicted log risk ratio at three latitudes (latitude model)

| Prediction from the latitude model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Latitude 20: predicted log risk ratio | -0.330569 | -0.330569 | 6.1e-16 | ok |
| Latitude 20: CI lower | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Latitude 20: CI upper | -0.0679681 | -0.0679681 | 7.9e-16 | ok |
| Latitude 20: prediction interval lower | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Latitude 20: prediction interval upper | 0.271322 | 0.271322 | 1.2e-15 | ok |
| Latitude 35: predicted log risk ratio | -0.767094 | -0.767094 | 1.2e-15 | ok |
| Latitude 35: CI lower | -0.982313 | -0.982313 | 7.8e-16 | ok |
| Latitude 35: CI upper | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Latitude 35: prediction interval lower | -1.34987 | -1.34987 | 2.9e-15 | ok |
| Latitude 35: prediction interval upper | -0.184314 | -0.184314 | 1.2e-15 | ok |
| Latitude 50: predicted log risk ratio | -1.20362 | -1.20362 | 3.8e-15 | ok |
| Latitude 50: CI lower | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Latitude 50: CI upper | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Latitude 50: prediction interval lower | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Latitude 50: prediction interval upper | -0.566049 | -0.566049 | 6.7e-16 | ok |

## Summary of the check

*About the counts.* The tables on this page list 57 values. The text below may count saved quantities that are not all listed in a table (it names 87), so its numbers can differ from the 57 listed here.

Across every number saved for this page (87 values, including the ones not shown above), the largest absolute difference from R is 8.3e-10 in the Python version. No value differs from R by more than 1e-6. The "Check" column in each table marks any single row over 1e-6 (0 rows flagged out of the rows shown). The slightly larger differences (around 1e-10) in the latitude-and-year model come from the numerical search for tau^2 stopping at a slightly different point; they are far below anything that matters.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
