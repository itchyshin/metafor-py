# Numbers checked against R: Knapp-Hartung adjustment and prediction intervals

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Knapp-Hartung adjustment and prediction intervals</p>
```

This page is for readers who want to see how closely the numbers of [Knapp-Hartung adjustment and prediction intervals](../../analyses/p4-knha-prediction.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Knapp-Hartung adjustment and prediction intervals](../../analyses/p4-knha-prediction.md)

```{raw} html
<p class="count-line" data-n="68" data-big="2.9e-12" data-bad="0"><strong>Values listed on this page: 68</strong> (Python beside R, in the tables below). Largest difference 2.9e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

for (tst in c("z", "knha", "adhoc")) {
  res <- rma(yi, vi, data = dat, method = "REML", test = tst)                  # random effects
  rg  <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML", test = tst)  # latitude
  p1  <- predict(res)
  p2  <- predict(rg, newmods = c(20, 35, 50))
  cat("re", tst, "ci.lb", res$ci.lb, "\n")
  cat("re", tst, "ci.ub", res$ci.ub, "\n")
  cat("re", tst, "pi.lb", p1$pi.lb, "\n")
  cat("re", tst, "pi.ub", p1$pi.ub, "\n")
  cat("lat", tst, "ci.lb", rg$ci.lb, "\n")
  cat("lat", tst, "ci.ub", rg$ci.ub, "\n")
  cat("lat", tst, "pred.pi.lb", p2$pi.lb, "\n")
  cat("lat", tst, "pred.pi.ub", p2$pi.ub, "\n")
}
```

## Python beside R

### Random-effects model, no moderators

| Random-effects model, no moderators | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Normal (z): estimate | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Normal (z): standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| Normal (z): test statistic | -3.97445 | -3.97445 | 4.4e-15 | ok |
| Normal (z): p value | 7.05427e-05 | 7.05427e-05 | 2.2e-19 | ok |
| Normal (z): CI lower | -1.0669 | -1.0669 | 2.9e-15 | ok |
| Normal (z): CI upper | -0.362167 | -0.362167 | 5.0e-16 | ok |
| Normal (z): prediction interval lower | -1.86669 | -1.86669 | 1.1e-15 | ok |
| Normal (z): prediction interval upper | 0.437628 | 0.437628 | 4.4e-16 | ok |
| Knapp-Hartung: estimate | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Knapp-Hartung: standard error | 0.180792 | 0.180792 | 4.2e-16 | ok |
| Knapp-Hartung: test statistic | -3.95224 | -3.95224 | 3.1e-15 | ok |
| Knapp-Hartung: p value | 0.00192002 | 0.00192002 | ≤ 6.5e-18 | ok |
| Knapp-Hartung: CI lower | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung: CI upper | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung: prediction interval lower | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung: prediction interval upper | 0.566952 | 0.566952 | 2.2e-12 | ok |
| Knapp-Hartung, ad hoc: estimate | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Knapp-Hartung, ad hoc: standard error | 0.180792 | 0.180792 | 4.2e-16 | ok |
| Knapp-Hartung, ad hoc: test statistic | -3.95224 | -3.95224 | 3.1e-15 | ok |
| Knapp-Hartung, ad hoc: p value | 0.00192002 | 0.00192002 | ≤ 6.5e-18 | ok |
| Knapp-Hartung, ad hoc: CI lower | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung, ad hoc: CI upper | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung, ad hoc: prediction interval lower | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung, ad hoc: prediction interval upper | 0.566952 | 0.566952 | 2.2e-12 | ok |

### Latitude model: the slope

| Latitude model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Normal (z): slope of latitude | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Normal (z): standard error of slope | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| Normal (z): test statistic of slope | -4.04439 | -4.04439 | 0 | ok |
| Normal (z): p value of slope | 5.24586e-05 | 5.24586e-05 | 2.6e-19 | ok |
| Normal (z): slope CI lower | -0.0432047 | -0.0432047 | 1.4e-17 | ok |
| Normal (z): slope CI upper | -0.0149986 | -0.0149986 | 2.1e-17 | ok |
| Normal (z): QM | 16.3571 | 16.3571 | 3.2e-14 | ok |
| Normal (z): p value of QM | 5.24586e-05 | 5.24586e-05 | 8.8e-20 | ok |
| Knapp-Hartung: slope of latitude | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Knapp-Hartung: standard error of slope | 0.00820154 | 0.00820154 | 1.7e-18 | ok |
| Knapp-Hartung: test statistic of slope | -3.54832 | -3.54832 | 1.3e-15 | ok |
| Knapp-Hartung: p value of slope | 0.00456555 | 0.00456555 | ≤ 9.2e-17 | ok |
| Knapp-Hartung: slope CI lower | -0.0471531 | -0.0471531 | 7.1e-14 | ok |
| Knapp-Hartung: slope CI upper | -0.0110502 | -0.0110502 | 7.1e-14 | ok |
| Knapp-Hartung: QM | 12.5905 | 12.5905 | 8.9e-15 | ok |
| Knapp-Hartung: p value of QM | 0.00456555 | 0.00456555 | 1.7e-17 | ok |
| Knapp-Hartung, ad hoc: slope of latitude | -0.0291017 | -0.0291017 | 3.5e-17 | ok |
| Knapp-Hartung, ad hoc: standard error of slope | 0.00820154 | 0.00820154 | 1.7e-18 | ok |
| Knapp-Hartung, ad hoc: test statistic of slope | -3.54832 | -3.54832 | 1.3e-15 | ok |
| Knapp-Hartung, ad hoc: p value of slope | 0.00456555 | 0.00456555 | ≤ 9.2e-17 | ok |
| Knapp-Hartung, ad hoc: slope CI lower | -0.0471531 | -0.0471531 | 7.1e-14 | ok |
| Knapp-Hartung, ad hoc: slope CI upper | -0.0110502 | -0.0110502 | 7.1e-14 | ok |
| Knapp-Hartung, ad hoc: QM | 12.5905 | 12.5905 | 8.9e-15 | ok |
| Knapp-Hartung, ad hoc: p value of QM | 0.00456555 | 0.00456555 | 1.7e-17 | ok |

### Latitude model: intervals at three latitudes

| Prediction from the latitude model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Normal (z), latitude 20: CI lower | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Normal (z), latitude 20: CI upper | -0.0679681 | -0.0679681 | 7.9e-16 | ok |
| Normal (z), latitude 20: prediction interval lower | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Normal (z), latitude 20: prediction interval upper | 0.271322 | 0.271322 | 1.2e-15 | ok |
| Normal (z), latitude 35: CI lower | -0.982313 | -0.982313 | 7.8e-16 | ok |
| Normal (z), latitude 35: CI upper | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Normal (z), latitude 35: prediction interval lower | -1.34987 | -1.34987 | 2.9e-15 | ok |
| Normal (z), latitude 35: prediction interval upper | -0.184314 | -0.184314 | 1.2e-15 | ok |
| Normal (z), latitude 50: CI lower | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Normal (z), latitude 50: CI upper | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Normal (z), latitude 50: prediction interval lower | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Normal (z), latitude 50: prediction interval upper | -0.566049 | -0.566049 | 6.7e-16 | ok |
| Knapp-Hartung, latitude 20: CI lower | -0.66669 | -0.66669 | 1.3e-12 | ok |
| Knapp-Hartung, latitude 20: CI upper | 0.00555263 | 0.00555263 | 1.3e-12 | ok |
| Knapp-Hartung, latitude 20: prediction interval lower | -1.02545 | -1.02545 | 2.7e-12 | ok |
| Knapp-Hartung, latitude 20: prediction interval upper | 0.364316 | 0.364316 | 2.7e-12 | ok |
| Knapp-Hartung, latitude 35: CI lower | -1.04257 | -1.04257 | 1.1e-12 | ok |
| Knapp-Hartung, latitude 35: CI upper | -0.49162 | -0.49162 | 1.1e-12 | ok |
| Knapp-Hartung, latitude 35: prediction interval lower | -1.43476 | -1.43476 | 2.6e-12 | ok |
| Knapp-Hartung, latitude 35: prediction interval upper | -0.0994309 | -0.0994309 | 2.6e-12 | ok |
| Knapp-Hartung, latitude 50: CI lower | -1.63423 | -1.63423 | 1.7e-12 | ok |
| Knapp-Hartung, latitude 50: CI upper | -0.773004 | -0.773004 | 1.7e-12 | ok |
| Knapp-Hartung, latitude 50: prediction interval lower | -1.94881 | -1.94881 | 2.9e-12 | ok |
| Knapp-Hartung, latitude 50: prediction interval upper | -0.458423 | -0.458423 | 2.9e-12 | ok |

## Summary of the check

All 186 numbers saved for this page agree between R and Python; the largest absolute difference from R is 2.9e-12. No value differs by more than 1e-6. This covers the normal and the t-based tests, the confidence intervals, and the prediction intervals under both distributions.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
