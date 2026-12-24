# Numbers checked against R: Giving effect sizes to rma(): variances or standard errors

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Giving effect sizes to rma(): variances or standard errors</p>
```

This page is for readers who want to see how closely the numbers of [Giving effect sizes to rma(): variances or standard errors](../../notes/input-to-rma-function.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Giving effect sizes to rma(): variances or standard errors](../../notes/input-to-rma-function.md)

```{raw} html
<p class="count-line" data-n="36" data-big="2.3e-14" data-bad="0"><strong>Values listed on this page: 36</strong> (Python beside R, in the tables below). Largest difference 2.3e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Giving effect sizes to rma(): sampling variances or standard errors (6 invented studies)
library(metafor)

# Our own made-up data: a standardized mean difference, its standard error and its sampling variance (se squared)
dat <- data.frame(study = 1:6,
                  d   = c(0.42, 0.15, 0.61, 0.28, -0.05, 0.37),
                  se  = c(0.21, 0.12, 0.30, 0.17, 0.25, 0.10),
                  var = c(0.0441, 0.0144, 0.0900, 0.0289, 0.0625, 0.0100))

# Right: the second argument is the sampling variance
fit_var <- rma(d, var, data = dat)

# Right: say by name which argument each column is
fit_named <- rma(yi = d, vi = var, data = dat)

# Right: hand over standard errors through sei
fit_sei <- rma(d, sei = se, data = dat)

# Right: square the standard errors yourself
fit_sq <- rma(d, se^2, data = dat)

# Wrong: standard errors in the place of the variances (no error is raised, only a warning about the name)
fit_wrong <- rma(d, se, data = dat)

fit_var
fit_wrong
```

## Python beside R

### Correct input: sampling variances as the second argument

| Correct input: sampling variances as the second argument | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate | 0.284948 | 0.284948 | 3.3e-16 | ok |
| Standard error | 0.0661767 | 0.0661767 | 1.4e-17 | ok |
| z value | 4.30586 | 4.30586 | 4.4e-15 | ok |
| p value | 1.66337e-05 | 1.66337e-05 | 1.2e-19 | ok |
| CI lower | 0.155244 | 0.155244 | 2.5e-16 | ok |
| CI upper | 0.414652 | 0.414652 | 3.9e-16 | ok |
| tau^2 | 0.00171786 | 0.00171786 | 5.6e-18 | ok |
| I^2 (percent) | 6.04304 | 6.04304 | 0 | ok |
| Q statistic (5 df) | 5.37119 | 5.37119 | 1.8e-15 | ok |
| p value of Q | 0.372277 | 0.372277 | 2.8e-16 | ok |
| Weight of study 1 (percent) | 9.55819 | 9.55819 | 1.8e-15 | ok |
| Weight of study 2 (percent) | 27.1708 | 27.1708 | 1.1e-14 | ok |

### Correct input: standard errors through sei

| Correct input: standard errors through sei | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate | 0.284948 | 0.284948 | 3.3e-16 | ok |
| Standard error | 0.0661767 | 0.0661767 | 1.4e-17 | ok |
| z value | 4.30586 | 4.30586 | 5.3e-15 | ok |
| p value | 1.66337e-05 | 1.66337e-05 | 1.1e-19 | ok |
| CI lower | 0.155244 | 0.155244 | 2.8e-16 | ok |
| CI upper | 0.414652 | 0.414652 | 3.3e-16 | ok |
| tau^2 | 0.00171786 | 0.00171786 | 1.1e-17 | ok |
| I^2 (percent) | 6.04304 | 6.04304 | 2.3e-14 | ok |
| Q statistic (5 df) | 5.37119 | 5.37119 | 1.8e-15 | ok |
| p value of Q | 0.372277 | 0.372277 | 2.8e-16 | ok |
| Weight of study 1 (percent) | 9.55819 | 9.55819 | 1.8e-15 | ok |
| Weight of study 2 (percent) | 27.1708 | 27.1708 | 1.1e-14 | ok |

### Wrong input: standard errors where variances belong

| Wrong input: standard errors where variances belong | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate | 0.287252 | 0.287252 | 1.1e-16 | ok |
| Standard error | 0.165952 | 0.165952 | 3.3e-16 | ok |
| z value | 1.73094 | 1.73094 | 2.2e-15 | ok |
| p value | 0.0834625 | 0.0834625 | 8.3e-17 | ok |
| CI lower | -0.0380069 | -0.0380069 | 6.9e-18 | ok |
| CI upper | 0.612511 | 0.612511 | 2.2e-16 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |
| Q statistic (5 df) | 1.11186 | 1.11186 | 1.8e-15 | ok |
| p value of Q | 0.953049 | 0.953049 | 3.3e-16 | ok |
| Weight of study 1 (percent) | 13.1142 | 13.1142 | 1.8e-14 | ok |
| Weight of study 2 (percent) | 22.9499 | 22.9499 | 2.1e-14 | ok |

### Right against wrong (R 5.3-4 values)

| Quantity | Variances given (right) | Standard errors given as variances (wrong) |
|---|---|---|
| Pooled estimate | 0.2849 | 0.2873 |
| Standard error | 0.0662 | 0.1660 |
| 95% confidence interval | 0.1552 to 0.4147 | -0.0380 to 0.6125 |
| p value | 0.00002 | 0.08346 |
| tau^2 | 0.0017 | 0.0000 |
| Q statistic (5 df) | 5.3712 | 1.1119 |
| Weight of study 2 (percent) | 27.17 | 22.95 |

## Summary of the check

The three tables set the R 5.3-4 value beside the Python value for 36 quantities. The largest absolute difference from R is
2.3e-14; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Every value was produced by the scripts in this folder
(`input.R`, `input.py`) and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
