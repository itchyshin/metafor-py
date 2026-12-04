# Numbers checked against R: Convergence problems with the rma() function

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Convergence problems with the rma() function</p>
```

This page is for readers who want to see how closely the numbers of [Convergence problems with the rma() function](../../notes/convergence-problems-rma.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Convergence problems with the rma() function](../../notes/convergence-problems-rma.md)

```{raw} html
<p class="count-line" data-n="25" data-big="6.4e-06" data-bad="1"><strong>Values listed on this page: 25</strong> (Python beside R, in the tables below). Largest difference 6.4e-06; 1 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Convergence of the tau^2 estimate in rma(): options, other estimators, other optimiser, likelihood values (12 invented effects)
library(metafor)

# Our own small data set: 12 effect sizes with known sampling variances (invented for this page)
yi <- c(0.41, 0.12, 0.75, -0.20, 0.33, 0.58, 0.05, 0.90, 0.27, 0.49, -0.08, 0.66)
vi <- c(0.05, 0.08, 0.04, 0.12, 0.06, 0.03, 0.10, 0.09, 0.07, 0.04, 0.11, 0.05)

# Default REML fit (Fisher scoring for tau^2)
fit <- rma(yi, vi, method = "REML")
fit

# Options that steer the iterative search
fit_init <- rma(yi, vi, method = "REML", control = list(tau2.init = 0.5))            # another starting value
fit_step <- rma(yi, vi, method = "REML", control = list(stepadj = 0.5))              # halve each update
fit_tight <- rma(yi, vi, method = "REML", control = list(maxiter = 200, threshold = 1e-8))  # more iterations, tighter stop

# Other estimators of tau^2
tau2_est <- sapply(c("ML", "EB", "PM", "DL", "HE"), function(m) rma(yi, vi, method = m)$tau2)
fit_pm <- rma(yi, vi, method = "PM", control = list(tau2.max = 50))   # wider search interval for Paule-Mandel

# Same model through the general optimiser-based function (random intercept for each effect size)
dat <- data.frame(yi = yi, vi = vi, id = seq_along(yi))
fit_mv <- rma.mv(yi, vi, random = ~ 1 | id, data = dat, method = "REML")
fit_nm <- rma.mv(yi, vi, random = ~ 1 | id, data = dat, method = "REML",
                 control = list(optimizer = "optim", optmethod = "Nelder-Mead"))

# Log-likelihood at fixed values of tau^2, and a profile over a grid
grid <- c(0, 0.01, 0.02, 0.05, 0.1)
ll_grid <- sapply(grid, function(t) logLik(rma(yi, vi, method = "REML", tau2 = t)))
prof <- profile(fit, xlim = c(0, 0.1), steps = 11, plot = FALSE)
```

## Python beside R

### Default REML fit and its search options

| Default REML fit and its search options | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, default (Fisher scoring) | 0.0158536 | 0.0158536 | 4.9e-17 | ok |
| Overall mean | 0.425646 | 0.425646 | 2.8e-16 | ok |
| Standard error of the mean | 0.0799014 | 0.0799014 | 0 | ok |
| Standard error of tau^2 | 0.0314206 | 0.0314206 | 2.8e-17 | ok |
| Restricted log-likelihood | -2.79635 | -2.79635 | 2.2e-15 | ok |
| tau^2 with tau2.init = 0.5 | 0.0158533 | 0.0158533 | 1.4e-17 | ok |
| tau^2 with stepadj = 0.5 | 0.0158659 | 0.0158659 | 3.8e-17 | ok |
| tau^2 with maxiter = 200, threshold = 1e-8 | 0.0158511 | 0.0158511 | 2.4e-17 | ok |

### Other estimators of tau^2

| Other estimators of tau^2 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| ML | 0.00605681 | 0.00605681 | 1.6e-17 | ok |
| EB | 0.0322109 | 0.0322109 | 4.9e-17 | ok |
| PM | 0.0321874 | 0.0321874 | 1.4e-17 | ok |
| PM with tau2.max = 50 | 0.0321978 | 0.0321978 | 2.8e-17 | ok |
| DL | 0.0256334 | 0.0256334 | 1.0e-17 | ok |
| HE | 0.0455697 | 0.0455697 | 4.9e-17 | ok |

### Optimiser-based route (rma.mv, REML)

| Optimiser-based route (rma.mv, REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2, default optimiser | 0.0158511 | 0.0158511 | 6.0e-12 | ok |
| sigma2, Nelder-Mead | 0.0158511 | 0.0158575 | 6.4e-06 | DIFFERENCE over 1e-6 |

### Log-likelihood at fixed tau^2 and profile

| Log-likelihood at fixed tau^2 and profile | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Restricted log-likelihood at tau^2 = 0 | -2.91297 | -2.91297 | 8.9e-16 | ok |
| Restricted log-likelihood at tau^2 = 0.01 | -2.80933 | -2.80933 | 4.4e-16 | ok |
| Restricted log-likelihood at tau^2 = 0.02 | -2.80185 | -2.80185 | 8.9e-16 | ok |
| Restricted log-likelihood at tau^2 = 0.05 | -3.04404 | -3.04404 | 3.6e-15 | ok |
| Restricted log-likelihood at tau^2 = 0.1 | -3.72089 | -3.72089 | 3.1e-15 | ok |
| Profile point 1 of 11 (tau^2 = 0.000): log-likelihood | -2.91297 | -2.91297 | 8.9e-16 | ok |
| Profile point 4 of 11 (tau^2 = 0.030): log-likelihood | -2.85133 | -2.85133 | 0 | ok |
| Profile point 7 of 11 (tau^2 = 0.060): log-likelihood | -3.1665 | -3.1665 | 4.0e-15 | ok |
| Profile point 11 of 11 (tau^2 = 0.100): log-likelihood | -3.72089 | -3.72089 | 3.1e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Profile of tau^2, R](../../notes/convergence-problems-rma_files/fig-profile-R.png)

## Summary of the check

*About the counts.* The tables on this page list 25 values. The text below may count saved quantities that are not all listed in a table (it names 1, 25), so its numbers can differ from the 25 listed here.

The tables above set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R in any of them is 6.4e-06; 1 quantities differ by more than 1e-6: sigma2, Nelder-Mead (6.4e-06). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

The one disagreement above 1e-6 is the Nelder-Mead fit of `rma.mv()`. R stops at 0.0158575, which is 6.4e-06 from its own default `rma.mv()` fit (0.0158511); the
likelihood is very flat there, and a derivative-free simplex search stops early.  Python reaches 0.0158511, 6.4e-06 from R, the same
value as its default fit, so its simplex search stops at a different point from R's. Both are valid stopping points of a flat likelihood; the difference is in where the search ends, not in the model. The
Fisher-scoring `rma()` value (0.0158536) lies 2.5e-06 from the default `rma.mv()` value, which is again the stopping threshold.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
